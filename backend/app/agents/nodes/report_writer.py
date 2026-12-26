from __future__ import annotations

import json

from app.agents.llm import get_llm
from app.agents.state import CaseState

SYSTEM_PROMPT = """Sen bir fraud inceleme raporu yazan asistansin. Sana yapilandirilmis
bulgular verilecek; bunlari bir insan reviewer'in hizlica okuyup karar verebilecegi,
akici ama kisa (en fazla 200 kelime) bir rapora cevir.

Kritik kural: Raporda yalnizca sana verilen bulgularda gecen TransactionID'lere referans ver.
Bulgularda olmayan hicbir TransactionID, tutar veya alan uydurma. Emin olmadigin hicbir
seyi rapora ekleme.
"""


def report_writer(state: CaseState) -> dict:
    llm = get_llm()

    feedback = ""
    if state.get("citation_issues"):
        feedback = (
            "\n\nONCEKI TASLAKTA SU SORUNLAR BULUNDU, DUZELT:\n- "
            + "\n- ".join(state["citation_issues"])
        )

    user_prompt = (
        f"Bulgular:\n- " + "\n- ".join(state["findings"])
        + f"\n\nML fraud skoru: {state['ml_score']:.3f}"
        + feedback
    )

    response = llm.invoke(
        [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt}]
    )
    return {"report": response.content, "revision_count": state.get("revision_count", 0) + 1}
