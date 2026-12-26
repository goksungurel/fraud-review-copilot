"""Egitilmis modeli yukleyip yeni islemlere fraud skoru verir.

Backend'in agent pipeline'ini tetikleyip tetiklemeyecegine karar vermesi
icin kullanilir: skor >= FLAG_THRESHOLD ise islem agent katmanina gider.
"""
from __future__ import annotations

import joblib
import pandas as pd

FLAG_THRESHOLD = 0.5


class FraudScorer:
    def __init__(self, model_path: str = "ml/model.pkl"):
        bundle = joblib.load(model_path)
        self.model = bundle["model"]
        self.feature_columns = bundle["feature_columns"]
        self.categorical_features = bundle["categorical_features"]

    def score(self, transaction_row: pd.DataFrame) -> float:
        row = transaction_row.reindex(columns=self.feature_columns)
        for col in self.categorical_features:
            if col in row.columns:
                row[col] = row[col].astype("category")
        return float(self.model.predict_proba(row)[:, 1][0])

    def should_flag(self, transaction_row: pd.DataFrame, threshold: float = FLAG_THRESHOLD) -> bool:
        return self.score(transaction_row) >= threshold
