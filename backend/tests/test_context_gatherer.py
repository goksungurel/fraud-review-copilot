"""`isFraud` etiketinin agent'a asla sizmadigini garanti eden test.

Bu, ground-truth label leakage'i (modelin/agent'in "cevabi" dogrudan
gormesi) engelleyen kritik bir guvenlik/metodoloji kontrolu -- bu yuzden
ayri bir test olarak var."""
from app.agents.nodes.context_gatherer import _sanitize


def test_sanitize_strips_isfraud_label():
    row = {"TransactionID": 1, "isFraud": 1, "TransactionAmt": 100.0}
    sanitized = _sanitize(row)
    assert "isFraud" not in sanitized
    assert sanitized == {"TransactionID": 1, "TransactionAmt": 100.0}


def test_sanitize_is_noop_when_label_absent():
    row = {"TransactionID": 1, "TransactionAmt": 100.0}
    assert _sanitize(row) == row
