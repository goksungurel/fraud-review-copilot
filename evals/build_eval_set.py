"""Ground-truth eval seti kurasyonu.

IEEE-CIS veri setinin gercek `isFraud` etiketini kullaniyoruz, bu yuzden
elle etiketleme gerekmiyor: ML modelinin flag'ledigi (skor >= FLAG_THRESHOLD)
islemler arasindan dengeli bir ornek aliyoruz --

- gercek fraud (isFraud=1)   -> ground truth karar: "block"
- yanlis pozitif (isFraud=0) -> ground truth karar: "allow"

Basitlestirme (bilinci bir tasarim karari): agent "escalate" derse bu
agreement hesaplamasinda "yanlis" sayilir, cunku ikili ground truth sadece
block/allow biliyor. Bu, escalate'in guvenli ama "tam dogru olmayan" bir
secim oldugunu yansitir -- run_eval.py ayrica escalate oranini da ayri
raporluyor (bu bir hata degil, bir temkinlilik sinyali).

Kullanim (proje kokunden):
    python3 evals/build_eval_set.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "ml"))

from features import build_features, feature_columns  # noqa: E402
from scorer import FLAG_THRESHOLD, FraudScorer  # noqa: E402
from train import time_based_split  # noqa: E402

N_PER_CLASS = 20
SEED = 42


def main():
    df = build_features(str(ROOT / "data"))
    _, val_df = time_based_split(df)
    feat_cols = feature_columns(df)

    scorer = FraudScorer(str(ROOT / "ml" / "model.pkl"))
    scores = scorer.model.predict_proba(val_df[feat_cols])[:, 1]
    val_df = val_df.assign(ml_score=scores)

    flagged = val_df[val_df["ml_score"] >= FLAG_THRESHOLD]
    frauds = flagged[flagged["isFraud"] == 1]
    false_positives = flagged[flagged["isFraud"] == 0]

    n_fraud = min(N_PER_CLASS, len(frauds))
    n_fp = min(N_PER_CLASS, len(false_positives))

    sample = pd.concat(
        [frauds.sample(n_fraud, random_state=SEED), false_positives.sample(n_fp, random_state=SEED)]
    )

    cases = []
    for _, row in sample.iterrows():
        cases.append(
            {
                "transaction_id": int(row["TransactionID"]),
                "ml_score": float(row["ml_score"]),
                "ground_truth_decision": "block" if row["isFraud"] == 1 else "allow",
            }
        )

    out_path = ROOT / "evals" / "cases.jsonl"
    with open(out_path, "w") as f:
        for c in cases:
            f.write(json.dumps(c) + "\n")

    print(f"{len(cases)} vaka yazildi -> {out_path} ({n_fraud} fraud, {n_fp} false-positive)")


if __name__ == "__main__":
    main()
