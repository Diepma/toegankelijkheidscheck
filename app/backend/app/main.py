"""The API of Toegankelijkheidscheck; everything lives under /api (nginx proxies it)."""

from fastapi import FastAPI

from app import version

app = FastAPI(title="Toegankelijkheidscheck", docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": version.current()}
