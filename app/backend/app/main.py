"""The API of Toegankelijkheidscheck; everything lives under /api (nginx proxies it)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app import db, scans, version
from app.models import Scan
from app.scan import criteria, helptext, urlguard


class StartScan(BaseModel):
    url: str


def create_app(runner: scans.Runner | None = None, rate_limit: scans.RateLimit | None = None) -> FastAPI:
    runner = runner or scans.Runner()
    rate_limit = rate_limit or scans.RateLimit()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        runner.start()
        try:
            yield
        finally:
            runner.stop()

    app = FastAPI(
        title="Toegankelijkheidscheck", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan
    )

    @app.get("/api/health")
    def health() -> JSONResponse:
        database = db.reachability()
        healthy = database == "ok"
        return JSONResponse(
            {"status": "ok" if healthy else "degraded", "version": version.current(), "database": database},
            status_code=200 if healthy else 503,
        )

    @app.post("/api/scans")
    def start_scan(body: StartScan, request: Request) -> JSONResponse:
        key = scans.client_key(request.headers.get("x-forwarded-for"), request.client and request.client.host)
        wait = rate_limit.allow(key)
        if wait:
            return JSONResponse(
                {"reason": "too_many", "message": scans.MESSAGES["too_many"]},
                status_code=429,
                headers={"Retry-After": str(wait)},
            )
        try:
            runner.policy.check(body.url)
        except urlguard.Refused as refused:
            return JSONResponse({"reason": refused.reason, "message": scans.MESSAGES[refused.reason]}, status_code=422)
        with db.session() as session:
            scan = Scan(url=body.url, status=scans.QUEUED)
            session.add(scan)
            session.commit()
            scan_id = scan.id
        runner.submit(scan_id)
        return JSONResponse(
            {"id": scan_id, "status": scans.QUEUED}, status_code=202, headers={"Location": f"/api/scans/{scan_id}"}
        )

    @app.get("/api/criteria")
    def norm() -> JSONResponse:
        """The 55 success criteria with their help, for the report (E2-F3-02); the same for every scan."""
        return JSONResponse(
            {
                "sources": criteria.SOURCES,
                "criteria": [
                    {
                        **criterion.view(),
                        "axe": "partly" if criterion.axe else "no",
                        "role": helptext.HELP[number].role,
                        "help": helptext.HELP[number].view(),
                    }
                    for number, criterion in criteria.CRITERIA.items()
                ],
            }
        )

    @app.get("/api/scans/{scan_id}")
    def get_scan(scan_id: int) -> JSONResponse:
        with db.session() as session:
            scan = session.get(Scan, scan_id)
            if scan is None:
                return JSONResponse({"reason": "not_found"}, status_code=404)
            return JSONResponse(scans.view(scan))

    return app


app = create_app()
