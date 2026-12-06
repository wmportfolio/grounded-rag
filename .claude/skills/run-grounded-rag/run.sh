#!/usr/bin/env bash
# Start/stop/smoke-test the Grounded Docs Assistant (FastAPI + Streamlit) headlessly.
# Usage (from the repo root):  .claude/skills/run-grounded-rag/run.sh setup|ingest|start|smoke|stop|status
set -euo pipefail
cd "$(dirname "$0")/../../.."
LOG=${LOG_DIR:-/tmp/grounded-rag}; mkdir -p "$LOG"
API=${API_PORT:-8000}; UI=${UI_PORT:-8501}
act() { . .venv/bin/activate; }

wait_url() { for _ in $(seq 1 60); do curl -sf "$1" >/dev/null && return 0; sleep 1; done; echo "timeout waiting for $1" >&2; return 1; }
wait_dead() { for _ in $(seq 1 20); do pgrep -f "$1" >/dev/null || return 0; sleep 0.5; done; }

case "${1:-}" in
  setup)  [ -d .venv ] || python3 -m venv .venv; act; pip install -q -r requirements.txt ;;
  ingest) act; python -m app.ingest ;;
  start)
    act
    [ -d data/chroma ] || python -m app.ingest
    pkill -f "uvicorn app.api:app" || true; wait_dead "uvicorn app.api:app"
    pkill -f "streamlit run ui/streamlit_app.py" || true; wait_dead "streamlit run ui/streamlit_app.py"
    nohup uvicorn app.api:app --port "$API" > "$LOG/api.log" 2>&1 &
    wait_url "http://localhost:$API/health"
    API_URL="http://localhost:$API" nohup streamlit run ui/streamlit_app.py --server.headless=true \
      --server.port="$UI" --browser.gatherUsageStats=false > "$LOG/ui.log" 2>&1 &
    wait_url "http://localhost:$UI/_stcore/health"
    echo "API http://localhost:$API  UI http://localhost:$UI  logs $LOG"; curl -s "http://localhost:$API/health"; echo ;;
  smoke)
    H=(-H 'content-type: application/json'); [ -n "${APP_API_KEY:-}" ] && H+=(-H "X-API-Key: $APP_API_KEY")
    curl -sf "http://localhost:$API/health"; echo
    curl -sf "${H[@]}" -X POST "http://localhost:$API/chat" -d '{"question":"What battery does the room sensor use?"}' \
      | python3 -c 'import json,sys;d=json.load(sys.stdin);assert d["grounded"] and "CR2477" in d["answer"],d;print("answerable OK:",d["citations"][0]["source"],"p.",d["citations"][0]["page"])'
    curl -sf "${H[@]}" -X POST "http://localhost:$API/chat" -d '{"question":"What is the parental leave policy?"}' \
      | python3 -c 'import json,sys;d=json.load(sys.stdin);assert not d["grounded"],d;print("refusal OK")' ;;
  stop)   pkill -f "uvicorn app.api:app" || true; pkill -f "streamlit run ui/streamlit_app.py" || true; echo stopped ;;
  status) pgrep -af "uvicorn app.api:app|streamlit run" || echo "not running" ;;
  *) echo "usage: $0 setup|ingest|start|smoke|stop|status"; exit 2 ;;
esac
