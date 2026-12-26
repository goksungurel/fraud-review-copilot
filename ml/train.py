"""LightGBM baseline egitimi -- IEEE-CIS Fraud Detection.

Zaman bazli split kullaniyoruz (random split degil): model production'da
*gelecekteki* islemleri skorlayacagi icin, validasyonu da zaman icinde
sonraki islemler uzerinde yapmak daha gercekci bir tahmin verir.

Kullanim:
    python ml/train.py
"""
from __future__ import annotations

import joblib
import lightgbm as lgb
import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_curve

from features import build_features, feature_columns

TIME_SPLIT_QUANTILE = 0.8  # ilk %80 zaman -> train, son %20 -> validation


def time_based_split(df, dt_col="TransactionDT", q=TIME_SPLIT_QUANTILE):
    cutoff = df[dt_col].quantile(q)
    train_df = df[df[dt_col] <= cutoff]
    val_df = df[df[dt_col] > cutoff]
    return train_df, val_df


def precision_recall_table(y_true, y_score, thresholds=(0.1, 0.2, 0.3, 0.5, 0.7, 0.9)):
    precision, recall, thr = precision_recall_curve(y_true, y_score)
    rows = []
    for t in thresholds:
        preds = (y_score >= t).astype(int)
        tp = ((preds == 1) & (y_true == 1)).sum()
        fp = ((preds == 1) & (y_true == 0)).sum()
        fn = ((preds == 0) & (y_true == 1)).sum()
        prec = tp / (tp + fp) if (tp + fp) else float("nan")
        rec = tp / (tp + fn) if (tp + fn) else float("nan")
        rows.append((t, prec, rec, int(preds.sum())))
    return rows


def main():
    df = build_features("data")
    feat_cols = feature_columns(df)
    train_df, val_df = time_based_split(df)

    X_train, y_train = train_df[feat_cols], train_df["isFraud"]
    X_val, y_val = val_df[feat_cols], val_df["isFraud"]

    pos_weight = (y_train == 0).sum() / max((y_train == 1).sum(), 1)

    categorical_feats = [c for c in feat_cols if str(X_train[c].dtype) == "category"]

    model = lgb.LGBMClassifier(
        n_estimators=1000,
        learning_rate=0.03,
        num_leaves=64,
        scale_pos_weight=pos_weight,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
    )
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        eval_metric="average_precision",
        categorical_feature=categorical_feats,
        callbacks=[lgb.early_stopping(50, first_metric_only=True), lgb.log_evaluation(50)],
    )

    val_scores = model.predict_proba(X_val)[:, 1]
    auc_pr = average_precision_score(y_val, val_scores)
    print(f"\nValidation AUC-PR: {auc_pr:.4f}  (fraud orani: {y_val.mean():.4%})\n")

    print(f"{'threshold':>10} {'precision':>10} {'recall':>10} {'n_flagged':>10}")
    for t, prec, rec, n in precision_recall_table(y_val.to_numpy(), val_scores):
        print(f"{t:>10.2f} {prec:>10.3f} {rec:>10.3f} {n:>10d}")

    joblib.dump({"model": model, "feature_columns": feat_cols, "categorical_features": categorical_feats}, "ml/model.pkl")
    print("\nModel kaydedildi: ml/model.pkl")


if __name__ == "__main__":
    main()
