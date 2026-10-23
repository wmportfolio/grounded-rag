"""Retrieval-augmented answering with citations and hallucination guards.

Three layers stop the bot from guessing:
  1. Retrieval gate - if no chunk clears MIN_RELEVANCE, we refuse without
     calling the LLM.
  2. Grounded prompt - the model may only use the numbered excerpts, must cite
     them as [n], and must reply NOT_FOUND when they don't contain the answer.
  3. Citation check - an answer with no valid [n] citation is treated as
     ungrounded and replaced by the refusal message.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

from langchain_core.messages import HumanMessage, SystemMessage

from app.config import NOT_FOUND_MESSAGE, settings
from app.ingest import get_store
from app.providers import extractive_answer, get_chat_model

SYSTEM_PROMPT = """You are an internal support assistant. Answer ONLY from the numbered document excerpts provided.

Rules:
- Use only facts stated in the excerpts. Do not use outside knowledge, and do not infer numbers, prices, dates or policies that are not written there.
- After every sentence that uses an excerpt, cite it with its number in square brackets, e.g. [2]. Cite only excerpts you actually used.
- If the excerpts do not contain the answer, reply with exactly: NOT_FOUND
- If they contain only part of the answer, give that part and state clearly what is not covered.
- Be concise and practical: a short direct answer first, then steps or details if useful."""

CONDENSE_PROMPT = """Rewrite the user's latest question as a standalone question, using the conversation only to resolve references like "it" or "that". Return only the rewritten question."""


@dataclass
class Citation:
    n: int
    source: str
    title: str
    page: int
    score: float
    snippet: str


@dataclass
class ChatResult:
    answer: str
    grounded: bool
    citations: list[Citation] = field(default_factory=list)
    retrieved: list[Citation] = field(default_factory=list)  # everything shown to the model
    standalone_question: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


class RAGService:
    def __init__(self):
        self.store = get_store()
        self.llm = get_chat_model()

    # ---- retrieval -------------------------------------------------------
    def retrieve(self, question: str) -> list[Citation]:
        hits = self.store.similarity_search_with_relevance_scores(question, k=settings.top_k)
        out = []
        for doc, score in hits:
            if score < settings.min_relevance:
                continue
            m = doc.metadata
            body = doc.page_content.split("\n", 1)[-1]
            out.append(Citation(n=len(out) + 1, source=m["source"], title=m.get("title", m["source"]),
                                page=int(m["page"]), score=round(float(score), 3), snippet=body))
        return out

    # ---- generation ------------------------------------------------------
    def _generate(self, question: str, ctx: list[Citation]) -> str:
        numbered = [(c.n, f"Document: {c.title} (page {c.page})\n{c.snippet}") for c in ctx]
        if self.llm is None:
            return extractive_answer(question, numbered)
        context = "\n\n".join(f"[{n}] {text}" for n, text in numbered)
        msgs = [SystemMessage(SYSTEM_PROMPT),
                HumanMessage(f"Excerpts:\n{context}\n\nQuestion: {question}")]
        return self.llm.invoke(msgs).content.strip()

    def _condense(self, question: str, history: list[dict]) -> str:
        if not history or self.llm is None:
            return question
        convo = "\n".join(f"{h['role']}: {h['content']}" for h in history[-6:])
        msgs = [SystemMessage(CONDENSE_PROMPT),
                HumanMessage(f"Conversation:\n{convo}\n\nLatest question: {question}")]
        return self.llm.invoke(msgs).content.strip() or question

    # ---- public API ------------------------------------------------------
    def ask(self, question: str, history: list[dict] | None = None) -> ChatResult:
        question = question.strip()
        standalone = self._condense(question, history or [])
        ctx = self.retrieve(standalone)
        if not ctx:
            return ChatResult(NOT_FOUND_MESSAGE, grounded=False, standalone_question=standalone)

        raw = self._generate(standalone, ctx)
        used = sorted({int(n) for n in re.findall(r"\[(\d+)\]", raw)} & {c.n for c in ctx})
        if raw.strip().upper().startswith("NOT_FOUND") or not used:
            return ChatResult(NOT_FOUND_MESSAGE, grounded=False, retrieved=ctx, standalone_question=standalone)

        cited = [c for c in ctx if c.n in used]
        # Append a human-readable source list so citations survive copy/paste.
        seen, refs = set(), []
        for c in cited:
            key = (c.title, c.page)
            if key not in seen:
                seen.add(key)
                refs.append(f"[{c.n}] {c.title}, p. {c.page}")
        answer = f"{raw}\n\nSources:\n" + "\n".join(refs)
        return ChatResult(answer, grounded=True, citations=cited, retrieved=ctx, standalone_question=standalone)
