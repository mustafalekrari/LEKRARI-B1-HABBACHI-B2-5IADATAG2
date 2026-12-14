"""Application FastAPI minimale qui n'expose que les routes du RAG."""
from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.rag_router import router as rag_router
from rag.generate import RagPipeline


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.rag = RagPipeline()
    yield


app = FastAPI(title="sentiment-app : RAG seul", lifespan=lifespan)
app.include_router(rag_router)


@app.get("/health")
def health() -> dict[str, str | bool]:
    return {"status": "ok", "rag": True}
