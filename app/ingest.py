"""Ingest PDFs into the vector store.

- Text is extracted page by page, so every chunk carries an exact page number.
- Each chunk is prefixed with its document title ("contextual header"), which
  helps retrieval when a chunk alone doesn't say what product/policy it covers.
- Chunk IDs are deterministic, and the collection is rebuilt on each run, so
  re-ingesting after adding/removing PDFs never leaves stale chunks behind.

Usage:  python -m app.ingest
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from app.config import settings
from app.providers import get_embeddings


def clean_text(text: str) -> str:
    text = text.replace("­", "")                  # soft hyphens
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)        # words hyphenated across lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s*\n\s*", "\n", text)
    return text.strip()


def doc_title(path: Path, reader: PdfReader) -> str:
    meta_title = (reader.metadata.title if reader.metadata else None) or ""
    return meta_title.strip() or path.stem.replace("_", " ")


def load_pdf(path: Path) -> tuple[list[Document], list[int]]:
    """Return one Document per page with text, plus a list of pages with no
    extractable text (likely scanned images that need OCR)."""
    reader = PdfReader(str(path))
    title = doc_title(path, reader)
    pages, empty = [], []
    for i, page in enumerate(reader.pages, start=1):
        text = clean_text(page.extract_text() or "")
        if len(text) < 20:
            empty.append(i)
            continue
        pages.append(Document(page_content=text, metadata={"source": path.name, "title": title, "page": i}))
    return pages, empty


def chunk_pages(pages: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = []
    for page in pages:
        for j, piece in enumerate(splitter.split_text(page.page_content)):
            meta = dict(page.metadata, chunk=j)
            content = f"Document: {meta['title']} (page {meta['page']})\n{piece}"
            chunks.append(Document(page_content=content, metadata=meta))
    return chunks


def chunk_id(doc: Document) -> str:
    key = f"{doc.metadata['source']}|{doc.metadata['page']}|{doc.metadata['chunk']}|{doc.page_content}"
    return hashlib.sha1(key.encode()).hexdigest()


def get_store() -> Chroma:
    return Chroma(
        collection_name=settings.collection,
        embedding_function=get_embeddings(),
        persist_directory=str(settings.chroma_dir),
        collection_metadata={"hnsw:space": "cosine"},
    )


def ingest(pdf_dir: Path | None = None) -> dict:
    pdf_dir = Path(pdf_dir or settings.pdf_dir)
    pdfs = sorted(pdf_dir.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"No PDFs found in {pdf_dir}")

    all_chunks, report = [], {"documents": 0, "pages": 0, "chunks": 0, "needs_ocr": {}}
    for path in pdfs:
        try:
            pages, empty = load_pdf(path)
        except Exception as e:  # corrupt/encrypted files shouldn't stop the run
            print(f"  ! skipped {path.name}: {e}")
            continue
        if empty:
            report["needs_ocr"][path.name] = empty
        chunks = chunk_pages(pages)
        all_chunks.extend(chunks)
        report["documents"] += 1
        report["pages"] += len(pages)
        print(f"  {path.name}: {len(pages)} pages -> {len(chunks)} chunks")

    store = get_store()
    store.reset_collection()  # full rebuild keeps the index in sync with the folder
    store = get_store()
    store.add_documents(all_chunks, ids=[chunk_id(c) for c in all_chunks])
    report["chunks"] = len(all_chunks)

    print(f"Indexed {report['chunks']} chunks from {report['documents']} documents "
          f"({'demo' if settings.demo_mode else 'OpenAI'} embeddings).")
    if report["needs_ocr"]:
        print("Pages with no extractable text (scanned? run OCR first):", report["needs_ocr"])
    return report


if __name__ == "__main__":
    ingest(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
