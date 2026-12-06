"""The API of Toegankelijkheidscheck; everything lives under /api (nginx proxies it)."""

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app import db, version

app = FastAPI(title="Toegankelijkheidscheck", docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/api/health")
def health() -> JSONResponse:
    database = db.reachability()
    healthy = database == "ok"
    return JSONResponse(
        {"status": "ok" if healthy else "degraded", "version": version.current(), "database": database},
        status_code=200 if healthy else 503,
    )
