import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.bootstrap import run_startup_bootstrap
from app.core.config import Settings, get_settings
from app.core.db import ensure_sqlite_parent_dir


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        ensure_sqlite_parent_dir()
        # Railway/Docker entrypoint runs migrations before Uvicorn; Vercel serverless does not.
        if os.getenv("VERCEL") == "1":
            run_startup_bootstrap()
        yield

    app = FastAPI(title="PyCourse Backend", version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)
    return app


app = create_app()
