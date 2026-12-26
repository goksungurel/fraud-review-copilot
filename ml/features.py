"""IEEE-CIS Fraud Detection icin feature engineering.

train_transaction.csv + train_identity.csv (TransactionID uzerinden left join) bekler.
LightGBM native kategorik destegini kullandigimiz icin kategorik kolonlari
label-encode ediyoruz (one-hot degil) ve NaN'lari oldugu gibi birakiyoruz.
"""
from __future__ import annotations

import warnings

import pandas as pd

warnings.filterwarnings("ignore", category=pd.errors.PerformanceWarning)

CATEGORICAL_COLS = [
    "ProductCD",
    "card1", "card2", "card3", "card4", "card5", "card6",
    "addr1", "addr2",
    "P_emaildomain", "R_emaildomain",
    "DeviceType", "DeviceInfo",
] + [f"M{i}" for i in range(1, 10)] + [f"id_{i:02d}" for i in (12, 15, 16, 23, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38)]


def load_raw(data_dir: str = "data") -> pd.DataFrame:
    tx = pd.read_csv(f"{data_dir}/train_transaction.csv")
    identity = pd.read_csv(f"{data_dir}/train_identity.csv")
    return tx.merge(identity, on="TransactionID", how="left")


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    seconds_in_day = 24 * 60 * 60
    df["hour_of_day"] = (df["TransactionDT"] % seconds_in_day) // 3600
    df["day_of_week"] = (df["TransactionDT"] // seconds_in_day) % 7
    return df


def add_email_match_feature(df: pd.DataFrame) -> pd.DataFrame:
    df["email_domain_match"] = (
        df["P_emaildomain"].fillna("missing") == df["R_emaildomain"].fillna("missing")
    ).astype(int)
    return df


def add_frequency_encodings(df: pd.DataFrame, cols: list[str] = ("card1", "card2", "addr1", "DeviceInfo")) -> pd.DataFrame:
    """Kart/cihaz basina gorulme sikligi -- basit bir 'velocity' sinyali.

    NOT: train setinin tamamindan hesaplaniyor; production'da bu sayaclarin
    online guncellenen bir store'dan (ornegin Redis) gelmesi gerekir, aksi
    halde gelecekteki veriyi gecmise sizdirmis (leakage) oluruz.
    """
    for col in cols:
        if col in df.columns:
            freq = df[col].map(df[col].value_counts())
            df[f"{col}_freq"] = freq
    return df


def encode_categoricals(df: pd.DataFrame) -> pd.DataFrame:
    for col in CATEGORICAL_COLS:
        if col in df.columns:
            df[col] = df[col].astype("category")
    return df


def build_features(data_dir: str = "data") -> pd.DataFrame:
    df = load_raw(data_dir)
    df = add_time_features(df)
    df = add_email_match_feature(df)
    df = add_frequency_encodings(df)
    df = encode_categoricals(df)
    return df.copy()  # defragment after many column inserts


def feature_columns(df: pd.DataFrame) -> list[str]:
    drop = {"TransactionID", "isFraud", "TransactionDT"}
    return [c for c in df.columns if c not in drop]
