from __future__ import annotations

from app.agents import context_store
from app.agents.state import CaseState

# LLM'e asla gosterilmeyecek alanlar (ground-truth label sizintisini onlemek icin)
_LABEL_FIELDS = {"isFraud"}


def _sanitize(row: dict) -> dict:
    return {k: v for k, v in row.items() if k not in _LABEL_FIELDS}


def context_gatherer(state: CaseState) -> dict:
    raw_transaction = context_store.get_transaction(state["transaction_id"])
    raw_history = context_store.get_history(state["transaction_id"])

    transaction = _sanitize(raw_transaction)
    history = [_sanitize(r) for r in raw_history]

    valid_ids = [transaction["TransactionID"]] + [h["TransactionID"] for h in history]

    return {
        "transaction": transaction,
        "history": history,
        "ground_truth_label": raw_transaction.get("isFraud"),
        "valid_transaction_ids": valid_ids,
        "revision_count": 0,
    }
