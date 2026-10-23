"""Central settings, read from environment variables (or a .env file)."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def _bool(name: str, default: bool) -> bool:
    v = os.getenv(name)
    return default if v is None else v.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    pdf_dir: Path = Path(os.getenv("PDF_DIR", ROOT / "data" / "pdfs"))
    chroma_dir: Path = Path(os.getenv("CHROMA_DIR", ROOT / "data" / "chroma"))
    collection: str = os.getenv("COLLECTION_NAME", "company_docs")

    # Smallish chunks suit support docs (FAQ entries, SOP steps): each chunk
    # tends to hold one topic, so citations point at the right page section.
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "700"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "120"))
    top_k: int = int(os.getenv("TOP_K", "5"))

    # Optional shared secret for the /chat endpoint (sent as X-API-Key).
    app_api_key: str = os.getenv("APP_API_KEY", "")

    # Demo mode runs fully offline (local hashing embeddings + extractive
    # answers) so the pipeline can be tested without an OpenAI key.
    demo_mode: bool = _bool("DEMO_MODE", default=not os.getenv("OPENAI_API_KEY"))

    # Chunks below this cosine relevance are ignored. If none pass, the bot
    # says it can't find the answer without calling the LLM at all.
    # Calibrate on the eval set: `python -m eval.run_eval` prints scores.
    min_relevance: float = float(os.getenv("MIN_RELEVANCE", "0.20" if demo_mode else "0.25"))


settings = Settings()

NOT_FOUND_MESSAGE = (
    "I couldn't find this in our documents, so I don't want to guess. "
    "Please check with a team lead or rephrase the question."
)
