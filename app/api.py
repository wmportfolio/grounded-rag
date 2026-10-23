"""FastAPI backend.

Run:  uvicorn app.api:app --host 0.0.0.0 --port 8000
Docs: http://localhost:8000/docs
"""
from __future__ import annotations

import logging
import time
from functools import lru_cache
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.config import settings
from app.rag import RAGService

log = logging.getLogger("rag.api")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

app = FastAPI(title="Grounded Docs Assistant", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    history: list[Turn] = Field(default_factory=list, description="Optional prior turns, for follow-up questions")


class CitationOut(BaseModel):
    source: str
    title: str
    page: int
    score: float
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    grounded: bool
    citations: list[CitationOut]
    latency_ms: int


@lru_cache
def get_service() -> RAGService:
    return RAGService()


def check_key(x_api_key: str | None = Header(default=None)):
    if settings.app_api_key and x_api_key != settings.app_api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key")


@app.get("/health")
def health():
    count = get_service().store._collection.count()
    return {"status": "ok", "chunks_indexed": count, "mode": "demo" if settings.demo_mode else "openai"}


@app.post("/chat", response_model=ChatResponse, dependencies=[Depends(check_key)])
def chat(req: ChatRequest):
    t0 = time.perf_counter()
    try:
        result = get_service().ask(req.question, [t.model_dump() for t in req.history])
    except Exception:
        log.exception("chat failed")
        raise HTTPException(status_code=502, detail="The assistant is temporarily unavailable.")
    ms = int((time.perf_counter() - t0) * 1000)
    log.info("q=%r grounded=%s sources=%s %dms", req.question[:80], result.grounded,
             [(c.source, c.page) for c in result.citations], ms)
    return ChatResponse(
        answer=result.answer,
        grounded=result.grounded,
        citations=[CitationOut(**{k: getattr(c, k) for k in CitationOut.model_fields}) for c in result.citations],
        latency_ms=ms,
    )
