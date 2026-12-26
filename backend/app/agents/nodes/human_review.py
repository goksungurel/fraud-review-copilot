from __future__ import annotations

from app.agents.state import CaseState

# Bu node'dan ONCE interrupt_before ile duruyoruz (bkz. graph.py).
# Graph, bir insan reviewer `human_decision`/`human_notes` alanlarini
# state'e yazip devam ettirene kadar burada bekler.
#
# TODO (Hafta 6-7): burada audit log'u Postgres'e yazacak gercek bir
# persistence cagrisi olacak. Su an icin pass-through.


def human_review(state: CaseState) -> dict:
    if state.get("human_decision") is None:
        raise RuntimeError(
            "human_review node'u human_decision olmadan calistirildi -- "
            "interrupt_before dogru ayarlanmamis olabilir."
        )
    return {}
