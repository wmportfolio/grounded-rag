"""Embedding and LLM providers.

Production uses OpenAI. Demo mode swaps in an offline embedding model and an
extractive answer generator so the whole pipeline (ingest, retrieval,
citations, refusal, API, UI, eval) can be exercised without an API key.
"""
from __future__ import annotations

import re

import numpy as np
from langchain_core.embeddings import Embeddings
from sklearn.feature_extraction.text import HashingVectorizer

from app.config import settings

_STOP = set(
    "a an the of to in on for and or is are was were be by with at from as it this that what how do does "
    "can i we you our my your if any there their which who when where why per up".split()
)


def _stem(t: str) -> str:
    for suf in ("ing", "ed", "es", "s"):
        if len(t) > len(suf) + 3 and t.endswith(suf):
            return t[: -len(suf)]
    return t


def tokens(text: str) -> list[str]:
    return [_stem(t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in _STOP]


class HashingEmbeddings(Embeddings):
    """Deterministic, offline bag-of-words embeddings (demo/testing only).
    Far weaker than real embeddings - it only matches shared words."""

    def __init__(self, n_features: int = 8192):
        self.vec = HashingVectorizer(
            n_features=n_features, analyzer=tokens, alternate_sign=False, norm="l2",
        )

    def _embed(self, texts: list[str]) -> list[list[float]]:
        m = self.vec.transform(texts).toarray().astype(np.float32)
        return m.tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text])[0]


def get_embeddings() -> Embeddings:
    if settings.demo_mode:
        return HashingEmbeddings()
    from langchain_openai import OpenAIEmbeddings

    return OpenAIEmbeddings(model=settings.embedding_model, api_key=settings.openai_api_key)


def get_chat_model():
    if settings.demo_mode:
        return None
    from langchain_openai import ChatOpenAI

    # temperature 0: answers should be repeatable and stick to the sources.
    return ChatOpenAI(model=settings.llm_model, temperature=0, api_key=settings.openai_api_key)


def extractive_answer(question: str, numbered_chunks: list[tuple[int, str]], max_sentences: int = 2) -> str:
    """Demo-mode 'LLM': return the source sentences that best match the question,
    each tagged with its [n] citation marker."""
    q = set(tokens(question))
    scored = []
    for n, text in numbered_chunks:
        body = text.split("\n", 1)[-1]  # drop the "Document: ..." header line
        # Section headings ("3. When to escalate...") sit on their own lines;
        # drop short heading lines, then rejoin wrapped lines into sentences.
        lines = [ln for ln in body.split("\n") if len(ln) > 60 or ln.rstrip().endswith(".")]
        body = " ".join(lines)
        for s in re.split(r"(?<=[.!?])\s+", body):
            st = set(tokens(s))
            if len(st) < 3:
                continue
            overlap = len(q & st)
            if overlap:
                scored.append((overlap / (len(q) ** 0.5 * len(st) ** 0.25), n, s.strip()))
    if not scored:
        return "NOT_FOUND"
    scored.sort(reverse=True)
    picked, seen = [], set()
    for _, n, s in scored:
        if s not in seen:
            picked.append(f"{s} [{n}]")
            seen.add(s)
        if len(picked) == max_sentences:
            break
    return " ".join(picked)
