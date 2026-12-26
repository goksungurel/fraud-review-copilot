"""evals/cases.jsonl uzerinde agent pipeline'ini calistirip agreement rate
ve citation accuracy raporlar.

Kullanim (proje kokunden, GOOGLE_API_KEY .env'de set edilmis olmali):
    python3 evals/run_eval.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from app.agents.graph import build_graph  # noqa: E402


def load_cases() -> list[dict]:
    with open(ROOT / "evals" / "cases.jsonl") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_case(graph, case: dict) -> dict:
    config = {"configurable": {"thread_id": f"eval-{case['transaction_id']}"}}
    try:
        graph.invoke({"transaction_id": case["transaction_id"], "ml_score": case["ml_score"]}, config)
        state = graph.get_state(config).values
        return {
            "transaction_id": case["transaction_id"],
            "ground_truth": case["ground_truth_decision"],
            "agent_decision": state["decision"],
            "confidence": state["confidence"],
            "citation_clean": len(state["citation_issues"]) == 0,
            "revision_count": state["revision_count"],
            "error": None,
        }
    except Exception as e:  # noqa: BLE001 -- eval script, tek bir vakanin hatasi tum kosuyu durdurmamali
        return {
            "transaction_id": case["transaction_id"],
            "ground_truth": case["ground_truth_decision"],
            "agent_decision": None,
            "confidence": None,
            "citation_clean": None,
            "revision_count": None,
            "error": str(e),
        }


def summarize(results: list[dict]) -> dict:
    ok = [r for r in results if r["error"] is None]
    n = len(ok)
    if n == 0:
        return {"n_total": len(results), "n_errored": len(results), "note": "tum vakalar hata verdi"}

    exact_match = sum(1 for r in ok if r["agent_decision"] == r["ground_truth"])
    escalated = sum(1 for r in ok if r["agent_decision"] == "escalate")
    citation_clean = sum(1 for r in ok if r["citation_clean"])
    avg_revisions = sum(r["revision_count"] for r in ok) / n

    return {
        "n_total": len(results),
        "n_errored": len(results) - n,
        "agreement_rate": round(exact_match / n, 3),
        "escalate_rate": round(escalated / n, 3),
        "citation_clean_rate": round(citation_clean / n, 3),
        "avg_revision_count": round(avg_revisions, 2),
    }


def main():
    cases = load_cases()
    graph = build_graph()

    results = []
    for i, case in enumerate(cases, 1):
        print(f"[{i}/{len(cases)}] TransactionID {case['transaction_id']} (ground truth: {case['ground_truth_decision']})...")
        result = run_case(graph, case)
        if result["error"]:
            print(f"  [HATA] {result['error']}")
        else:
            match = "OK" if result["agent_decision"] == result["ground_truth"] else "FARKLI"
            print(f"  -> agent: {result['agent_decision']} (guven {result['confidence']:.2f}) [{match}]")
        results.append(result)

    summary = summarize(results)
    print("\n=== OZET ===")
    for k, v in summary.items():
        print(f"{k}: {v}")

    out_path = ROOT / "evals" / "results.json"
    with open(out_path, "w") as f:
        json.dump({"summary": summary, "results": results}, f, indent=2, ensure_ascii=False)
    print(f"\nDetayli sonuclar -> {out_path}")


if __name__ == "__main__":
    main()
