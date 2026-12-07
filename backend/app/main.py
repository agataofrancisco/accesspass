"""Aplicação FastAPI do AccessPass."""

from __future__ import annotations

from fastapi import FastAPI

from .subscriptions.router import router as subscriptions_router
from .webhooks.router import router as webhooks_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="AccessPass",
        version="0.1.0",
        docs_url="/docs",
        redoc_url=None,
    )

    app.include_router(subscriptions_router)
    app.include_router(webhooks_router)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
