"""Evaluate answer quality on a fixed question set and write eval/report.md.

Metrics (no extra dependencies):
  - Retrieval hit rate   : the expected document+page is among retrieved chunks
  - Citation accuracy    : the answer cites the expected document+page
  - Answer correctness   : the answer contains every key fact (string match)
  - Refusal accuracy     : unanswerable questions get "not found", not a guess
  - False refusal rate   : answerable questions wrongly refused

Optional: --ragas adds RAGAS faithfulness / answer relevancy / context precision
(needs `pip install ragas` and an OpenAI key; not available in demo mode).

Usage:  python -m eval.run_eval [--questions eval/questions.json] [--ragas]
"""
from __future__ import annotations

import argparse
import json
import statistics
from datetime import date
from pathlib import Path

from app.config import settings
from app.rag import RAGService

HERE = Path(__file__).parent


def pct(n, d):
    return f"{(100 * n / d):.0f}%" if d else "n/a"


def run(questions_path: Path, use_ragas: bool) -> dict:
    qs = json.loads(questions_path.read_text())
    svc = RAGService()
    rows = []
    for q in qs:
        r = svc.ask(q["question"])
        exp = (q.get("expected_source"), q.get("expected_page"))
        retrieved = {(c.source, c.page) for c in r.retrieved}
        cited = {(c.source, c.page) for c in r.citations}
        facts_ok = all(f.lower() in r.answer.lower() for f in q.get("key_facts", []))
        top_score = max((c.score for c in r.retrieved), default=0.0)
        rows.append({
            **q, "answer": r.answer, "grounded": r.grounded, "top_score": top_score,
            "retrieval_hit": exp in retrieved if q["answerable"] else None,
            "citation_ok": exp in cited if q["answerable"] else None,
            "correct": (r.grounded and facts_ok) if q["answerable"] else (not r.grounded),
            "contexts": [c.snippet for c in r.retrieved],
        })

    ans = [r for r in rows if r["answerable"]]
    una = [r for r in rows if not r["answerable"]]
    summary = {
        "questions": len(rows),
        "retrieval_hit_rate": pct(sum(r["retrieval_hit"] for r in ans), len(ans)),
        "citation_accuracy": pct(sum(r["citation_ok"] for r in ans), len(ans)),
        "answer_correctness": pct(sum(r["correct"] for r in ans), len(ans)),
        "refusal_accuracy": pct(sum(r["correct"] for r in una), len(una)),
        "false_refusal_rate": pct(sum(not r["grounded"] for r in ans), len(ans)),
        "mean_top_score_answerable": round(statistics.mean(r["top_score"] for r in ans), 3) if ans else None,
        "mean_top_score_unanswerable": round(statistics.mean(r["top_score"] for r in una), 3) if una else None,
    }
    if use_ragas:
        summary.update(run_ragas(ans))
    write_report(summary, rows)
    return summary


def run_ragas(rows: list[dict]) -> dict:
    if settings.demo_mode:
        print("RAGAS skipped: needs an OpenAI key (demo mode is on).")
        return {}
    try:
        from datasets import Dataset
        from ragas import evaluate
        from ragas.metrics import answer_relevancy, context_precision, faithfulness
    except ImportError:
        print("RAGAS skipped: pip install ragas datasets")
        return {}
    ds = Dataset.from_list([{
        "question": r["question"], "answer": r["answer"], "contexts": r["contexts"] or [""],
        "ground_truth": "; ".join(r.get("key_facts", [])),
    } for r in rows])
    res = evaluate(ds, metrics=[faithfulness, answer_relevancy, context_precision])
    df = res.to_pandas()
    return {f"ragas_{m}": round(float(df[m].mean()), 3)
            for m in ("faithfulness", "answer_relevancy", "context_precision") if m in df}


def write_report(summary: dict, rows: list[dict]):
    mode = "demo (offline embeddings, extractive answers)" if settings.demo_mode else f"OpenAI ({settings.llm_model}, {settings.embedding_model})"
    lines = [
        "# Evaluation report", "",
        f"Date: {date.today()} · Mode: {mode} · top_k={settings.top_k} · min_relevance={settings.min_relevance}", "",
        "## Summary", "", "| Metric | Value |", "|---|---|",
        *[f"| {k.replace('_', ' ')} | {v} |" for k, v in summary.items()], "",
        "## Per question", "",
        "| # | Question | Expected | Retrieved? | Cited? | Correct? | Top score |", "|---|---|---|---|---|---|---|",
    ]
    mark = {True: "✅", False: "❌", None: "—"}
    for r in rows:
        exp = f"{r['expected_source']} p.{r['expected_page']}" if r["answerable"] else "*refuse*"
        lines.append(f"| {r['id']} | {r['question']} | {exp} | {mark[r['retrieval_hit']]} | "
                     f"{mark[r['citation_ok']]} | {mark[r['correct']]} | {r['top_score']:.2f} |")
    lines += ["", "## Answers", ""]
    for r in rows:
        lines += [f"**{r['id']}. {r['question']}**", "", "> " + r["answer"].replace("\n", "\n> "), ""]
    (HERE / "report.md").write_text("\n".join(lines))
    (HERE / "results.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", type=Path, default=HERE / "questions.json")
    ap.add_argument("--ragas", action="store_true")
    a = ap.parse_args()
    s = run(a.questions, a.ragas)
    print(json.dumps(s, indent=2))
    print(f"Report written to {HERE / 'report.md'}")
