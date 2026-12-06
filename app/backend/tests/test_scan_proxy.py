"""The filtering proxy on its own, spoken to with raw sockets: CONNECT, refusals, odd requests, uploads."""

import socket

import pytest

from app.scan.proxy import BLOCKED_HEADER, FilteringProxy, Policy
from tests.netutil import closed_port


def _talk(proxy: FilteringProxy, request: bytes, then: bytes = b"") -> bytes:
    with socket.create_connection(("127.0.0.1", proxy.port), timeout=5) as conn:
        conn.sendall(request)
        if then:
            first = conn.recv(4096)
            conn.sendall(then)
            rest = b""
            while chunk := conn.recv(65536):
                rest += chunk
            return first + rest
        received = b""
        while chunk := conn.recv(65536):
            received += chunk
        return received


@pytest.fixture
def proxy(test_policy):
    with FilteringProxy(test_policy, max_bytes=10 * 1024 * 1024) as running:
        yield running


def test_a_plain_request_is_forwarded_with_its_query(proxy, test_pages):
    request = f"GET {test_pages}/good.html?x=1 HTTP/1.1\r\nHost: x\r\nProxy-Connection: keep-alive\r\n\r\n"
    answer = _talk(proxy, request.encode())
    assert answer.startswith(b"HTTP/1.0 200") or answer.startswith(b"HTTP/1.1 200")
    assert b"Een toegankelijke testpagina" in answer


def test_a_refused_request_gets_403_and_is_listed(proxy, decoy):
    answer = _talk(proxy, f"GET {decoy.url}/secret HTTP/1.1\r\nHost: x\r\n\r\n".encode())
    assert answer.startswith(b"HTTP/1.1 403")
    assert BLOCKED_HEADER.encode() in answer
    assert proxy.traffic.blocked == [f"{decoy.url}/secret"]
    assert decoy.hits == []


def test_connect_opens_a_tunnel_to_an_allowed_address(proxy, test_pages):
    port = test_pages.rsplit(":", 1)[1]
    answer = _talk(
        proxy,
        f"CONNECT 127.0.0.1:{port} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n\r\n".encode(),
        then=b"GET /good.html HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n",
    )
    assert answer.startswith(b"HTTP/1.1 200 Connection established")
    assert b"Een toegankelijke testpagina" in answer


def test_connect_to_an_internal_address_is_refused(proxy, decoy):
    answer = _talk(proxy, f"CONNECT 127.0.0.2:{decoy.server_address[1]} HTTP/1.1\r\n\r\n".encode())
    assert answer.startswith(b"HTTP/1.1 403")
    assert decoy.hits == []


def test_a_request_body_is_passed_on(proxy, test_pages):
    answer = _talk(
        proxy,
        f"POST {test_pages}/good.html HTTP/1.1\r\nHost: x\r\nContent-Length: 5\r\n\r\nhello".encode(),
    )
    # The test server does not take POST; what matters is that the request reached it and its answer came back.
    assert answer.startswith(b"HTTP/1.0 501") or answer.startswith(b"HTTP/1.1 501")


def test_a_garbled_request_is_dropped(proxy):
    assert _talk(proxy, b"NONSENSE\r\n\r\n") == b""


def test_an_allowed_address_where_nothing_listens_is_dropped(test_pages):
    policy = Policy(address_allowed=lambda address, port: str(address) == "127.0.0.1", connect_timeout=2)
    with FilteringProxy(policy, max_bytes=1024) as proxy:
        assert _talk(proxy, f"GET http://127.0.0.1:{closed_port()}/ HTTP/1.1\r\n\r\n".encode()) == b""


def test_the_proxy_can_be_stopped_before_it_served(test_policy):
    proxy = FilteringProxy(test_policy, max_bytes=1)
    proxy._thread.start()
    proxy.__exit__(None, None, None)
