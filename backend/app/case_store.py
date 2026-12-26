"""Case kaydi + agent graph'ini calistiran servis katmani.

DATABASE_URL set edilmisse (docker-compose / production), hem agent'in
tam state'i (PostgresSaver uzerinden) hem de ozet case/audit kayitlari
Postgres'te kalicidir. Set edilmemisse (ornegin `python3 run_case.py` ile
hizli bir lokal deneme) `_cases` sozlugu gecici bir ozet onbellegi olarak
kullanilir -- fonksiyon imzalari her iki durumda da aynidir.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

from app.agents.graph import build_graph
from app.core.config import settings

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT / "ml"))

from scorer import FLAG_THRESHOLD  # noqa: E402

_graph = build_graph()
_cases: dict[int, dict] = {}


def _config(transaction_id: int) -> dict:
    return {"configurable": {"thread_id": str(transaction_id)}}


def _persist(state: dict, event_type: str) -> None:
    if not settings.database_url:
        return

    from app.db import AuditLogEntry, CaseRecord, get_session, init_db

    init_db()
    with get_session() as session:
        record = session.get(CaseRecord, state["transaction_id"])
        if record is None:
            record = CaseRecord(transaction_id=state["transaction_id"], ml_score=state["ml_score"])
            session.add(record)

        record.decision = state.get("decision")
        record.confidence = state.get("confidence")
        record.decision_rationale = state.get("decision_rationale")
        record.report = state.get("report")
        citation_issues = state.get("citation_issues")
        record.citation_clean = (len(citation_issues) == 0) if citation_issues is not None else None
        record.revision_count = state.get("revision_count")
        record.human_decision = state.get("human_decision")
        record.human_notes = state.get("human_notes")

        session.add(
            AuditLogEntry(
                transaction_id=state["transaction_id"],
                event_type=event_type,
                payload={
                    "decision": state.get("decision"),
                    "confidence": state.get("confidence"),
                    "human_decision": state.get("human_decision"),
                    "human_notes": state.get("human_notes"),
                },
            )
        )
        session.commit()


def _record_to_summary(record) -> dict:
    return {
        "transaction_id": record.transaction_id,
        "ml_score": record.ml_score,
        "decision": record.decision,
        "confidence": record.confidence,
        "human_decision": record.human_decision,
    }


def process_case(transaction_id: int, ml_score: float) -> dict:
    config = _config(transaction_id)
    _graph.invoke({"transaction_id": transaction_id, "ml_score": ml_score}, config)
    state = _graph.get_state(config).values
    _cases[transaction_id] = state
    _persist(state, event_type="agent_decision")
    return state


def submit_human_decision(transaction_id: int, decision: str, notes: str | None) -> dict:
    config = _config(transaction_id)
    _graph.update_state(config, {"human_decision": decision, "human_notes": notes})
    state = _graph.invoke(None, config)
    _cases[transaction_id] = state
    _persist(state, event_type="human_decision")
    return state


def list_cases() -> list[dict]:
    if settings.database_url:
        from app.db import CaseRecord, get_session, init_db

        init_db()
        with get_session() as session:
            records = session.query(CaseRecord).order_by(CaseRecord.transaction_id.desc()).all()
            return [_record_to_summary(r) for r in records]
    return sorted(_cases.values(), key=lambda s: s["transaction_id"], reverse=True)


def get_case(transaction_id: int) -> dict | None:
    """Tam detay (transaction/history/findings/report) agent graph'inin
    checkpointer'indan gelir -- DATABASE_URL set edilmisse bu PostgresSaver
    sayesinde process yeniden baslasa bile kalicidir."""
    snapshot = _graph.get_state(_config(transaction_id))
    return snapshot.values or None


@lru_cache(maxsize=1)
def _validation_pool():
    """Demo/ingest amacli: validation donemindeki islemleri ML skoruyla
    birlikte dondurur. Gercek bir sistemde bu, canli bir islem akisindan
    (stream) gelir; burada demo kolayligi icin dataset'in kendisinden
    bir 'gelecek islem akisi' simule ediyoruz."""
    from features import build_features, feature_columns  # noqa: E402
    from scorer import FraudScorer  # noqa: E402
    from train import time_based_split  # noqa: E402

    df = build_features(str(_ROOT / "data"))
    _, val_df = time_based_split(df)
    feat_cols = feature_columns(df)

    scorer = FraudScorer(str(_ROOT / "ml" / "model.pkl"))
    scores = scorer.model.predict_proba(val_df[feat_cols])[:, 1]
    return val_df.assign(ml_score=scores).sort_values("ml_score", ascending=False)


def demo_flagged_transactions(n: int, threshold: float = FLAG_THRESHOLD) -> list[tuple[int, float]]:
    pool = _validation_pool()
    already_processed = {s["transaction_id"] for s in list_cases()}
    flagged = pool[pool["ml_score"] >= threshold]
    picked = flagged[~flagged["TransactionID"].isin(already_processed)].head(n)
    return list(zip(picked["TransactionID"].astype(int), picked["ml_score"].astype(float)))
