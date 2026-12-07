"""Serve the dashboard and preserve both direct and /api-prefixed API URLs."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


def dashboard_app(api, dist: Path, lifespan):
    index = dist / "index.html"
    if not index.is_file():
        raise RuntimeError(f"Dashboard build is missing {index}")

    web = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    @web.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(index, headers={"Cache-Control": "no-cache"})

    web.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")
    web.mount("/api", api, name="dashboard-api")
    web.mount("/", api, name="direct-api")
    return web
