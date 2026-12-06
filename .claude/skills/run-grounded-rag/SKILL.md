---
name: run-grounded-rag
description: Run, start, stop, smoke-test, screenshot or drive the Grounded Docs Assistant (FastAPI RAG API + Streamlit chat UI over PDFs). Use when asked to launch the app, ask it questions, check a change in the running API or UI, take a UI screenshot, re-ingest PDFs, or run its tests/eval.
---

# Run the Grounded Docs Assistant

A RAG chatbot: `app/ingest.py` indexes `data/pdfs/` into Chroma (`data/chroma/`), `app/api.py` (FastAPI, port 8000) answers with citations, and `ui/streamlit_app.py` (port 8501) is a chat front end that calls the API. Agents drive it with two committed tools:

- `.claude/skills/run-grounded-rag/run.sh`: setup, ingest, start, smoke (curl), stop, status
- `.claude/skills/run-grounded-rag/ui_driver.cjs`: headless Chromium (Playwright) that types questions into the Streamlit chat, prints the answers and saves a screenshot

All paths are relative to the repo root. Without `OPENAI_API_KEY` everything runs offline in **demo mode** (hashing embeddings, extractive answers). That's how all of the commands below were verified.

## Prerequisites
Python 3.12+ (verified on 3.13) and Node with the preinstalled `playwright` (only for the UI driver). No apt packages needed.

## Setup and run (agent path)
```bash
S=.claude/skills/run-grounded-rag
$S/run.sh setup      # creates .venv, pip install -r requirements.txt (~15 s)
$S/run.sh start      # ingests if data/chroma is missing, starts API :8000 + UI :8501 in background
$S/run.sh smoke      # /health, one answerable question (must cite CR2477, Room_Sensor_Quick_Start.pdf p.1), one refusal
node $S/ui_driver.cjs --out /tmp/grounded-rag/ui.png "How long is the warranty on the T2 Pro?" "What is the parental leave policy?"
$S/run.sh stop
```
Logs go to `/tmp/grounded-rag/{api,ui}.log` (override with `LOG_DIR`). Ports: `API_PORT`, `UI_PORT`.

`ui_driver.cjs` prints the sidebar status (`Connected · 14 chunks indexed · demo mode`), then a `Q:`/`A:` block per question (the answer includes the `Sources:` line), and writes a full-page screenshot. Open the PNG to check the rendering.

Ask the API directly:
```bash
curl -s -X POST localhost:8000/chat -H 'content-type: application/json' \
  -d '{"question":"What battery does the room sensor use?"}'
```

## Direct invocation (no server)
For changes inside `app/rag.py`, `app/providers.py` or `app/ingest.py`:
```bash
. .venv/bin/activate
DEMO_MODE=true python -c "
from app.rag import RAGService
r = RAGService().ask('How long is the warranty on the T2 Pro?')
print(r.grounded, r.answer); print([(c.source, c.page, c.score) for c in r.citations])"
```
Re-index after changing PDFs or chunking: `$S/run.sh ingest`, then `$S/run.sh start` (see Gotchas).

## Tests and eval
```bash
. .venv/bin/activate
DEMO_MODE=true pytest -q          # 6 tests, ~2 s
python -m eval.run_eval           # 22 questions; prints metrics, rewrites eval/report.md
```

## Run (human path)
`uvicorn app.api:app --port 8000` and `streamlit run ui/streamlit_app.py` in two terminals, then open http://localhost:8501. Docker Compose (`docker compose --profile ingest run --rm ingest && docker compose up -d api ui`) is in the README but was not verified here; there is no Docker in this container.

## Gotchas
- **Re-ingesting while the API runs breaks it.** `python -m app.ingest`, `run.sh ingest` **and `pytest`** (its session fixture calls `ingest()`) rebuild `data/chroma/`. The running API keeps a stale collection handle, so `/health` returns 500 and `/chat` returns 502 "The assistant is temporarily unavailable." Fix: `$S/run.sh start`, which restarts both servers.
- **Restart race.** Right after `pkill`, the old uvicorn still answers `/health`, so a naive health loop "succeeds" against the dying process and the next requests get connection refused. `run.sh start` waits for the old process to exit first.
- **`eval.run_eval` modifies a tracked file** (`eval/report.md`). Run `git checkout eval/report.md` if you didn't mean to change it.
- **Follow-up questions aren't rewritten in demo mode.** `_condense()` needs the LLM, so `"and for the Room Sensor?"` is searched as-is. It still finds the Room Sensor warranty, but don't use demo mode to judge follow-up quality.
- **Demo mode lowers `MIN_RELEVANCE` to 0.20** (0.25 with OpenAI), so relevance scores and refusal behaviour differ between modes.
- **API key.** If `APP_API_KEY` is set, `/chat` returns 401 without `X-API-Key`. `run.sh smoke` sends the header when `APP_API_KEY` is set in its environment. The UI reads the same variable. Questions shorter than 2 characters return 422.
- **Empty index doesn't error.** With no `data/chroma`, `/health` reports `chunks_indexed: 0` and every question gets the "couldn't find this" refusal. Check `chunks_indexed` before blaming retrieval.
- **Streamlit `innerText` includes icon names.** Text like `keyboard_double_arrow_left` and `smart_toy` comes from Material icon ligatures. The driver filters these for the sidebar line; they still appear inside `A:` blocks.

## Troubleshooting
- `run.sh smoke` fails with `curl: (22)` or the API log shows `Exception in ASGI application` after an ingest or test run → `$S/run.sh start`.
- UI sidebar says "Backend not reachable" → the API isn't up on `API_URL` (default http://localhost:8000). Check `/tmp/grounded-rag/api.log`.
- `curl` exit 7 (connection refused) right after a restart → you hit the restart race. Use `run.sh start` rather than a manual `pkill` and relaunch.
