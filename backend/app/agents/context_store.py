"""Flag'lenen bir islemle iliskili gecmis islemleri bulur.

IEEE-CIS veri setinde gercek bir 'musteri profili' tablosu yok; bu yuzden
'gecmis' burada ayni card1 degerine sahip ve flag'lenen islemden *once*
gerceklesmis (TransactionDT daha kucuk) satirlar olarak tanimlaniyor --
kart bazli bir islem gecmisi simulasyonu.

NOT (production notu): Burada tum CSV bir kere RAM'e yukleniyor ve card1'e
gore gruplaniyor. Gercek bir sistemde bu, duşuk-gecikmeli bir islem
deposundan (ornegin Postgres + card_id index, ya da bir feature store)
gelir; CSV'yi her istekte diskten okumak production'da kabul edilemez.
"""
from __future__ import annotations

from functools import lru_cache

import pandas as pd

CONTEXT_COLUMNS = [
    "TransactionID", "TransactionDT", "TransactionAmt", "isFraud",
    "ProductCD", "card1", "card2", "card3", "card4", "card5", "card6",
    "addr1", "addr2", "dist1", "dist2",
    "P_emaildomain", "R_emaildomain",
]

MAX_HISTORY_ROWS = 10


@lru_cache(maxsize=1)
def _load_store(data_dir: str = "data") -> pd.DataFrame:
    tx = pd.read_csv(f"{data_dir}/train_transaction.csv", usecols=CONTEXT_COLUMNS)
    identity = pd.read_csv(f"{data_dir}/train_identity.csv", usecols=["TransactionID", "DeviceType", "DeviceInfo"])
    merged = tx.merge(identity, on="TransactionID", how="left")
    return merged.sort_values("TransactionDT")


def get_transaction(transaction_id: int, data_dir: str = "data") -> dict:
    store = _load_store(data_dir)
    row = store[store["TransactionID"] == transaction_id]
    if row.empty:
        raise ValueError(f"TransactionID {transaction_id} bulunamadi")
    return _row_to_dict(row.iloc[0])


def get_history(transaction_id: int, data_dir: str = "data", max_rows: int = MAX_HISTORY_ROWS) -> list[dict]:
    store = _load_store(data_dir)
    current = store[store["TransactionID"] == transaction_id].iloc[0]

    same_card = store[
        (store["card1"] == current["card1"])
        & (store["TransactionDT"] < current["TransactionDT"])
        & (store["TransactionID"] != transaction_id)
    ].tail(max_rows)

    return [_row_to_dict(r) for _, r in same_card.iterrows()]


def _row_to_dict(row: pd.Series) -> dict:
    d = row.where(pd.notnull(row), None).to_dict()
    d["TransactionID"] = int(d["TransactionID"])
    return d
