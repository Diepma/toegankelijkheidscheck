"""Scans in the background (E2-F2-01): a queue, one worker thread per backend, the outcome in PostgreSQL.

A scan is queued, running, done (with its result) or failed (with a reason that has a message in Dutch and English).
The worker runs one scan at a time; a scan the backend was busy with when it stopped is failed as interrupted on the
next start. RateLimit keeps one client from starting more than a few scans a minute.
"""

import dataclasses
import logging
import math
import queue
import threading
import time
from collections import deque
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import update

from app import db
from app.models import Scan
from app.scan import criteria, engine, urlguard
from app.scan.engine import ScanAborted, ScanResult
from app.scan.proxy import Policy

log = logging.getLogger(__name__)

QUEUED, RUNNING, DONE, FAILED = "queued", "running", "done", "failed"

MESSAGES: dict[str, dict[str, str]] = {
    **urlguard.MESSAGES,
    **engine.ABORT_MESSAGES,
    "error": {
        "nl": "De scan is onverwacht gestopt. Probeer het opnieuw.",
        "en": "The scan stopped unexpectedly. Try again.",
    },
    "interrupted": {
        "nl": "De scan is onderbroken doordat de app opnieuw startte. Start hem opnieuw.",
        "en": "The scan was interrupted because the app restarted. Start it again.",
    },
    "too_many": {
        "nl": "Je hebt de afgelopen minuut te veel scans gestart. Wacht even en probeer het opnieuw.",
        "en": "You started too many scans in the last minute. Wait a moment and try again.",
    },
}

ScanFunction = Callable[[str, Policy], ScanResult]


def _now() -> datetime:
    return datetime.now(UTC)


def result_json(result: ScanResult) -> dict[str, Any]:
    return {
        "axe_version": result.axe_version,
        "violations": [dataclasses.asdict(finding) for finding in result.violations],
        "needs_review": [dataclasses.asdict(finding) for finding in result.needs_review],
        "blocked": list(result.blocked),
        "criteria": criteria.views(
            number for finding in result.violations + result.needs_review for number in finding.criteria
        ),
        "to_check": criteria.to_check(
            (number for finding in result.violations for number in finding.criteria),
            (number for finding in result.needs_review for number in finding.criteria),
        ),
    }


class Runner:
    """The scans of this backend, one at a time, on a thread of its own."""

    def __init__(self, policy: Policy | None = None, scan: ScanFunction = engine.scan):
        self.policy = policy or Policy()
        self._scan = scan
        self._queue: queue.Queue[int | None] = queue.Queue()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self.fail_interrupted()
        self._thread = threading.Thread(target=self._work, name="scan-runner", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 60) -> None:
        if self._thread:
            self._queue.put(None)
            self._thread.join(timeout)
            self._thread = None

    def submit(self, scan_id: int) -> None:
        self._queue.put(scan_id)

    def _work(self) -> None:
        while (scan_id := self._queue.get()) is not None:
            try:
                self.run_one(scan_id)
            except Exception:  # the worker must outlive any one scan
                log.exception("scan %s: the runner could not record the outcome", scan_id)

    def run_one(self, scan_id: int) -> None:
        with db.session() as session:
            scan = session.get(Scan, scan_id)
            if scan is None or scan.status != QUEUED:
                return
            scan.status, scan.started_at = RUNNING, _now()
            session.commit()
            url = scan.url
        result, reason = None, None
        try:
            result = result_json(self._scan(url, self.policy))
        except (ScanAborted, urlguard.Refused) as error:
            reason = error.reason
        except Exception:
            log.exception("scan %s stopped unexpectedly", scan_id)
            reason = "error"
        with db.session() as session:
            scan = session.get(Scan, scan_id)
            scan.status = DONE if reason is None else FAILED
            scan.result, scan.reason, scan.finished_at = result, reason, _now()
            session.commit()

    @staticmethod
    def fail_interrupted() -> None:
        with db.session() as session:
            session.execute(
                update(Scan)
                .where(Scan.status.in_((QUEUED, RUNNING)))
                .values(status=FAILED, reason="interrupted", finished_at=_now())
            )
            session.commit()


class RateLimit:
    """At most `per_minute` starts per client in any 60 seconds."""

    def __init__(self, per_minute: int = 10, clock: Callable[[], float] = time.monotonic):
        self.per_minute = per_minute
        self._clock = clock
        self._seen: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str) -> int:
        """0 when the start may go (and counts it); otherwise the seconds to wait."""
        now = self._clock()
        with self._lock:
            seen = self._seen.setdefault(key, deque())
            while seen and seen[0] <= now - 60:
                seen.popleft()
            if len(seen) >= self.per_minute:
                return max(1, math.ceil(seen[0] + 60 - now))
            seen.append(now)
            # Forget clients that started nothing in the last minute, so the table does not grow without end.
            for quiet in [k for k, times in self._seen.items() if times[-1] <= now - 60]:
                del self._seen[quiet]
            return 0

    def tracked(self) -> set[str]:
        with self._lock:
            return set(self._seen)


def client_key(forwarded_for: str | None, peer: str | None) -> str:
    """Who starts a scan: the address nginx saw (the last X-Forwarded-For entry; the backend is reachable only
    through nginx, D-08), else the direct peer."""
    if forwarded_for:
        last = forwarded_for.split(",")[-1].strip()
        if last:
            return last
    return peer or "unknown"


def view(scan: Scan) -> dict[str, Any]:
    return {
        "id": scan.id,
        "url": scan.url,
        "status": scan.status,
        "created_at": scan.created_at.isoformat(),
        "finished_at": scan.finished_at.isoformat() if scan.finished_at else None,
        "reason": scan.reason,
        "message": MESSAGES.get(scan.reason) if scan.reason else None,
        "result": scan.result,
    }
