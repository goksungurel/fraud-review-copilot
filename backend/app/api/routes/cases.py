from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app import case_store

router = APIRouter(prefix="/cases", tags=["cases"])


class FlagRequest(BaseModel):
    transaction_id: int
    ml_score: float


class DecisionRequest(BaseModel):
    decision: Literal["approved", "overridden"]
    notes: str | None = None


def _summary(state: dict) -> dict:
    return {
        "transaction_id": state["transaction_id"],
        "ml_score": state["ml_score"],
        "decision": state.get("decision"),
        "confidence": state.get("confidence"),
        "human_decision": state.get("human_decision"),
        "status": "awaiting_human_review" if state.get("human_decision") is None else "closed",
    }


@router.get("")
def list_cases():
    return [_summary(s) for s in case_store.list_cases()]


@router.post("")
def flag_case(req: FlagRequest):
    state = case_store.process_case(req.transaction_id, req.ml_score)
    return state


@router.post("/demo-sample")
def demo_sample(n: int = 3):
    """Demo/dashboard kolayligi: validation setinden henuz islenmemis N
    flag'li islem secip agent pipeline'indan gecirir. Gercek bir sistemde
    bu endpoint olmaz, islemler canli bir stream/queue'dan gelir."""
    picks = case_store.demo_flagged_transactions(n)
    return [_summary(case_store.process_case(tid, score)) for tid, score in picks]


@router.get("/{transaction_id}")
def get_case(transaction_id: int):
    state = case_store.get_case(transaction_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Case bulunamadi")
    return state


@router.post("/{transaction_id}/decision")
def submit_decision(transaction_id: int, req: DecisionRequest):
    if case_store.get_case(transaction_id) is None:
        raise HTTPException(status_code=404, detail="Case bulunamadi")
    return case_store.submit_human_decision(transaction_id, req.decision, req.notes)
