# Grounded Docs Assistant

A RAG chatbot that answers support questions **only** from your own PDFs, cites the document and page for every answer, and says so when the answer isn't in the documents.

Stack: Python · LangChain · OpenAI (`gpt-4o-mini`, `text-embedding-3-small`) · Chroma · FastAPI · Streamlit · Docker.

> The PDFs in `data/pdfs/` are **fictional** sample documents for an invented company ("Brightline Home"). Replace them with your own and re-run ingestion; no code changes needed.

---

## Quick start (Docker)

```bash
cp .env.example .env              # add OPENAI_API_KEY
# put your PDFs in data/pdfs/
docker compose --profile ingest run --rm ingest    # build the index
docker compose up -d api ui
```

- Chat UI: http://localhost:8501
- API docs: http://localhost:8000/docs

## Quick start (local)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # add OPENAI_API_KEY
python -m app.ingest              # index data/pdfs/
uvicorn app.api:app --port 8000   # terminal 1
streamlit run ui/streamlit_app.py # terminal 2
```

**No API key yet?** Leave `OPENAI_API_KEY` empty and everything runs in *demo mode* (offline keyword embeddings and extractive answers). Useful for trying the flow and running tests; use OpenAI for real quality.

## API

`POST /chat`

```json
{ "question": "How long is the warranty on the T2 Pro?",
  "history": [] }
```

Response:

```json
{
  "answer": "The Lumen T2 Pro has a 3-year limited warranty [1].\n\nSources:\n[1] Warranty Policy, p. 1",
  "grounded": true,
  "citations": [{"source": "Warranty_Policy.pdf", "title": "Warranty Policy", "page": 1, "score": 0.62, "snippet": "..."}],
  "latency_ms": 840
}
```

- `grounded: false` means the bot declined because the documents don't cover the question.
- `history` (optional) lets follow-ups like "and for the Room Sensor?" work.
- Set `APP_API_KEY` in `.env` to require an `X-API-Key` header.
- `GET /health` returns status and the number of indexed chunks.

## How it avoids guessing

1. **Retrieval gate.** Chunks below `MIN_RELEVANCE` are dropped. If nothing relevant is found, the bot declines without calling the LLM.
2. **Grounded prompt.** The model gets numbered excerpts, must cite each claim as `[n]`, and must reply `NOT_FOUND` if the excerpts don't contain the answer. Temperature is 0.
3. **Citation check.** Answers without a valid citation are replaced with the "couldn't find this" message.

## How ingestion works

- Text is extracted **page by page**, so every chunk has an exact page number.
- Light cleanup: soft hyphens, words split across lines, extra whitespace.
- Chunks of ~700 characters with 120 overlap; each is prefixed with its document title to improve retrieval.
- The index is rebuilt on each run, so adding or deleting PDFs never leaves stale content.
- Pages with no extractable text are reported. These are usually scans and need OCR (e.g. `ocrmypdf`) before ingestion.

## Evaluation

```bash
python -m eval.run_eval            # writes eval/report.md
python -m eval.run_eval --ragas    # + RAGAS metrics (pip install ragas datasets)
```

Edit `eval/questions.json` to use your own questions. Each answerable question lists the expected document, page and key facts; unanswerable ones check that the bot declines. Metrics: retrieval hit rate, citation accuracy, answer correctness, refusal accuracy, false refusal rate, and mean relevance scores (use these to calibrate `MIN_RELEVANCE`).

## Tests

```bash
DEMO_MODE=true pytest -q
```

## Project layout

```
app/
  config.py      settings from .env
  providers.py   OpenAI models (+ offline demo fallbacks)
  ingest.py      PDF -> clean pages -> chunks -> Chroma
  rag.py         retrieval, grounded generation, citation check
  api.py         FastAPI app
ui/streamlit_app.py
eval/            questions.json, run_eval.py, report.md
scripts/generate_sample_pdfs.py
tests/
data/pdfs/       your documents
```

## Swapping components

- **Vector DB:** Chroma (embedded, persisted to `data/chroma/`) suits ~80 PDFs and needs no extra service. For multi-instance hosting, swap `get_store()` in `app/ingest.py` for `langchain_postgres.PGVector` or `langchain_qdrant.QdrantVectorStore`.
- **Models:** set `LLM_MODEL` / `EMBEDDING_MODEL`. Re-run ingestion after changing the embedding model.
