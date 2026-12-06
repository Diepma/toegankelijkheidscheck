"""The browser's only way out: a filtering HTTP proxy on 127.0.0.1, one per scan (E2-F1-02, F-03).

Chromium sends every request through it, loopback included: the page itself, every redirect (a new request), every
image, script and font, and HTTPS as CONNECT. Each one passes urlguard.check with the scan's policy; the proxy then
connects to exactly the address it checked (no second DNS lookup, so DNS rebinding cannot slip in) and counts the bytes
that come back. A refused request gets 403 and is listed in `blocked`; past `max_bytes` every connection is cut.
"""

from __future__ import annotations

import asyncio
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from app.scan import urlguard

BLOCKED_HEADER = "X-Toegankelijkheidscheck-Blocked"
_HOP_BY_HOP = {"proxy-connection", "proxy-authorization", "connection", "keep-alive", "te", "trailer", "upgrade"}
_MAX_HEAD = 64 * 1024


@dataclass
class Policy:
    """Where a scan may go: the resolver and the address rule (public internet by default)."""

    resolve: urlguard.Resolver = urlguard.system_resolver
    address_allowed: Callable[[urlguard.IPAddress, int], bool] | None = None
    connect_timeout: float = 10.0

    def check(self, url: str) -> urlguard.Allowed:
        return urlguard.check(url, resolve=self.resolve, address_allowed=self.address_allowed)


@dataclass
class Traffic:
    blocked: list[str] = field(default_factory=list)
    received: int = 0
    too_large: bool = False


class FilteringProxy:
    def __init__(self, policy: Policy, max_bytes: int):
        self.policy = policy
        self.max_bytes = max_bytes
        self.traffic = Traffic()
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._loop.run_forever, daemon=True)
        self._server: asyncio.Server | None = None
        self._writers: set[asyncio.StreamWriter] = set()
        self.port = 0

    def __enter__(self) -> FilteringProxy:
        self._thread.start()
        self._server = asyncio.run_coroutine_threadsafe(self._start(), self._loop).result(10)
        self.port = self._server.sockets[0].getsockname()[1]
        return self

    def __exit__(self, *exc) -> None:
        asyncio.run_coroutine_threadsafe(self._stop(), self._loop).result(10)
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(10)
        self._loop.close()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    async def _start(self) -> asyncio.Server:
        return await asyncio.start_server(self._handle, "127.0.0.1", 0, limit=_MAX_HEAD)

    async def _stop(self) -> None:
        if self._server is None:
            return
        self._server.close()
        for writer in list(self._writers):
            writer.close()
        await self._server.wait_closed()

    async def _handle(self, client_reader: asyncio.StreamReader, client_writer: asyncio.StreamWriter) -> None:
        self._writers.add(client_writer)
        try:
            await self._serve(client_reader, client_writer)
        except (ConnectionError, asyncio.IncompleteReadError, asyncio.LimitOverrunError, ValueError, OSError):
            pass
        finally:
            self._writers.discard(client_writer)
            client_writer.close()

    async def _serve(self, client_reader: asyncio.StreamReader, client_writer: asyncio.StreamWriter) -> None:
        head = await client_reader.readuntil(b"\r\n\r\n")
        request_line, *header_lines = head.decode("latin-1").split("\r\n")
        method, target, version = request_line.split(" ")
        url = f"https://{target}/" if method == "CONNECT" else target
        try:
            allowed = self.policy.check(url)
        except urlguard.Refused:
            self.traffic.blocked.append(url)
            await self._refuse(client_writer)
            return
        upstream_reader, upstream_writer = await self._connect(allowed)
        self._writers.add(upstream_writer)
        try:
            if method == "CONNECT":
                client_writer.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
                await client_writer.drain()
            else:
                upstream_writer.write(self._origin_request(method, target, version, header_lines))
                await upstream_writer.drain()
            await self._pipe_both(client_reader, client_writer, upstream_reader, upstream_writer)
        finally:
            self._writers.discard(upstream_writer)
            upstream_writer.close()

    async def _connect(self, allowed: urlguard.Allowed) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
        last: Exception = ConnectionError("no address")
        for address in allowed.addresses:
            try:
                return await asyncio.wait_for(
                    asyncio.open_connection(address, allowed.port), self.policy.connect_timeout
                )
            except (OSError, TimeoutError) as error:
                last = error
        raise ConnectionError(str(last))

    @staticmethod
    def _origin_request(method: str, target: str, version: str, header_lines: list[str]) -> bytes:
        parts = urlsplit(target)
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query
        kept = [
            line for line in header_lines
            if line and line.split(":", 1)[0].strip().lower() not in _HOP_BY_HOP
        ]
        lines = [f"{method} {path} {version}", *kept, "Connection: close", "", ""]
        return "\r\n".join(lines).encode("latin-1")

    async def _refuse(self, writer: asyncio.StreamWriter) -> None:
        body = b"Blocked by Toegankelijkheidscheck: not a public address."
        writer.write(
            b"HTTP/1.1 403 Forbidden\r\n"
            + f"{BLOCKED_HEADER}: 1\r\nContent-Type: text/plain\r\nContent-Length: {len(body)}\r\n".encode()
            + b"Connection: close\r\n\r\n"
            + body
        )
        await writer.drain()

    async def _pipe_both(self, client_reader, client_writer, upstream_reader, upstream_writer) -> None:
        async def up() -> None:
            while chunk := await client_reader.read(65536):
                upstream_writer.write(chunk)
                await upstream_writer.drain()

        async def down() -> None:
            while chunk := await upstream_reader.read(65536):
                self.traffic.received += len(chunk)
                if self.traffic.received > self.max_bytes:
                    self.traffic.too_large = True
                    return
                client_writer.write(chunk)
                await client_writer.drain()

        tasks = [asyncio.ensure_future(up()), asyncio.ensure_future(down())]
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        if tasks[1] not in done:
            # The browser stopped sending; let the answer finish.
            await tasks[1]
        for task in pending:
            task.cancel()
