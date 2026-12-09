"""FastAPI app.

Run (dev):   uv run uvicorn assistant.api.main:create_app --factory --reload --port 8000
Docs:        http://localhost:8000/docs
"""
import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from ..agent import ToolCallingAgent
from ..config import Settings, get_settings
from ..factory import make_agent_factory
from .routes import router
from .sessions import SessionStore


def create_app(
    agent_factory: Callable[[], ToolCallingAgent] | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    """`agent_factory` lets tests inject a fake LLM; in production it is built from settings."""
    settings = settings or get_settings()
    logging.basicConfig(level=logging.INFO)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        factory = agent_factory or make_agent_factory(settings)   # fails fast if key missing
        app.state.sessions = SessionStore(factory, settings.max_sessions)
        yield

    app = FastAPI(
        title="Smart Personal Assistant API",
        version="0.1.0",
        lifespan=lifespan
    )
    app.state.settings = settings

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router, prefix="/api")

    # Optional: serve the built React app (npm run build) from the same server.
    dist = Path(settings.frontend_dist)
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")

    return app
