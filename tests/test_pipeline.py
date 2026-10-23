"""End-to-end tests. Run in offline demo mode, so no API key or network needed:
    DEMO_MODE=true pytest -q
"""
import os

os.environ.setdefault("DEMO_MODE", "true")
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")

import pytest
from fastapi.testclient import TestClient

from app.config import NOT_FOUND_MESSAGE, settings
from app.ingest import chunk_pages, clean_text, ingest, load_pdf


@pytest.fixture(scope="session", autouse=True)
def index(tmp_path_factory):
    if not any(settings.pdf_dir.glob("*.pdf")):
        from scripts.generate_sample_pdfs import build
        build()
    return ingest()


@pytest.fixture(scope="session")
def client():
    from app.api import app
    return TestClient(app)


def test_clean_text_joins_hyphenated_words():
    assert clean_text("instal-\nlation   guide") == "installation guide"


def test_chunks_carry_source_and_page():
    pdf = next(settings.pdf_dir.glob("*.pdf"))
    pages, _ = load_pdf(pdf)
    chunks = chunk_pages(pages)
    assert chunks
    for c in chunks:
        assert c.metadata["source"] == pdf.name
        assert c.metadata["page"] >= 1
        assert c.page_content.startswith("Document: ")


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["chunks_indexed"] > 0


def test_answer_has_citation_with_document_and_page(client):
    r = client.post("/chat", json={"question": "What battery does the room sensor use?"}).json()
    assert r["grounded"] is True
    assert "CR2477" in r["answer"]
    assert "Sources:" in r["answer"]
    assert r["citations"][0]["source"] == "Room_Sensor_Quick_Start.pdf"
    assert r["citations"][0]["page"] == 1


def test_refuses_when_answer_not_in_documents(client):
    r = client.post("/chat", json={"question": "What is the company's parental leave policy?"}).json()
    assert r["grounded"] is False
    assert r["answer"] == NOT_FOUND_MESSAGE
    assert r["citations"] == []


def test_rejects_empty_question(client):
    assert client.post("/chat", json={"question": ""}).status_code == 422
