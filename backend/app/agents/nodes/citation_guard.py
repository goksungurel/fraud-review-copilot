"""Halusinasyon kontrolu: rapor sadece context_gatherer'in topladigi gercek
TransactionID'lere mi referans veriyor?

Bilincli olarak deterministik (regex + set membership) yazildi, bir LLM'e
sormuyoruz -- bir LLM'in kendi halusinasyonunu denetlemesi guvenilmez bir
guvenlik kontrolu olur. IEEE-CIS TransactionID'leri 7 basamakli oldugu ve
bu veri setindeki islem tutarlari bu uzunluga ulasmadigi icin 6+ basamakli
bare integer'lari TransactionID adayi sayiyoruz.
"""
from __future__ import annotations

import re

from app.agents.state import CaseState

_ID_PATTERN = re.compile(r"\b\d{6,}\b")


def citation_guard(state: CaseState) -> dict:
    cited_ids = {int(m) for m in _ID_PATTERN.findall(state["report"])}
    valid_ids = set(state["valid_transaction_ids"])

    unknown_ids = cited_ids - valid_ids
    issues = [
        f"Rapor, context'te bulunmayan TransactionID {tid}'e referans veriyor"
        for tid in sorted(unknown_ids)
    ]
    return {"citation_issues": issues}
