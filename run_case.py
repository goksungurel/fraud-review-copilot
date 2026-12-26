"""Tek bir flag'lenmis islemi agent pipeline'indan uctan uca gecirir.

Kullanim (proje kokunden):
    python3 run_case.py                  # validation setinden ornek bir flag secer
    python3 run_case.py --transaction-id 3000123

Not: GOOGLE_API_KEY ortam degiskeni/.env dosyasi gerekir (bkz. .env.example).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "ml"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from app.agents.graph import build_graph  # noqa: E402
from app.core.config import settings  # noqa: E402
from features import build_features, feature_columns  # noqa: E402
from scorer import FLAG_THRESHOLD, FraudScorer  # noqa: E402
from train import time_based_split  # noqa: E402


def pick_sample_transaction_id() -> tuple[int, float]:
    """Validation donemindeki (zaman bazli split'in son %20'si) en yuksek
    skorlu islemi secer -- demo icin 'ilginc' bir vaka garantiler."""
    df = build_features(str(ROOT / "data"))
    _, val_df = time_based_split(df)

    scorer = FraudScorer(str(ROOT / "ml" / "model.pkl"))
    feat_cols = feature_columns(df)

    scores = scorer.model.predict_proba(val_df[feat_cols])[:, 1]
    best_idx = scores.argmax()
    return int(val_df.iloc[best_idx]["TransactionID"]), float(scores[best_idx])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--transaction-id", type=int, default=None)
    args = parser.parse_args()

    if args.transaction_id is not None:
        transaction_id, ml_score = args.transaction_id, 1.0
    else:
        print("Validation setinden ornek bir flag'lenen islem seciliyor...")
        transaction_id, ml_score = pick_sample_transaction_id()

    print(f"\n=== TransactionID {transaction_id} (ML skoru: {ml_score:.3f}, esik: {FLAG_THRESHOLD}) ===\n")

    graph = build_graph()
    config = {"configurable": {"thread_id": str(transaction_id)}}

    initial_state = {"transaction_id": transaction_id, "ml_score": ml_score}
    graph.invoke(initial_state, config)  # context_gatherer -> ... -> human_review'dan ONCE durur

    state = graph.get_state(config).values
    print("--- INVESTIGATOR BULGULARI ---")
    for f in state["findings"]:
        print(f"- {f}")

    print(f"\n--- RAPOR (revizyon sayisi: {state['revision_count']}) ---")
    print(state["report"])

    if state["citation_issues"]:
        print(f"\n[!] citation_guard uyarisi (cozulemedi): {state['citation_issues']}")
    else:
        print("\n[OK] citation_guard: rapor yalnizca gercek TransactionID'lere referans veriyor")

    print(f"\n--- AGENT ONERISI ---")
    print(f"Karar: {state['decision']} (guven: {state['confidence']:.2f})")
    print(f"Gerekce: {state['decision_rationale']}")

    print("\n--- INSAN ONAYI SIMULE EDILIYOR ---")
    graph.update_state(config, {"human_decision": "approved", "human_notes": "demo onayi"})
    final = graph.invoke(None, config)
    print(f"Son durum: human_decision={final['human_decision']!r}")

    if settings.google_api_key == "":
        print("\n[UYARI] GOOGLE_API_KEY bos -- yukaridaki cagrilar muhtemelen hata verdi.")


if __name__ == "__main__":
    main()
