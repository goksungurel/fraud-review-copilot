from __future__ import annotations

from typing import Literal, TypedDict


class CaseState(TypedDict):
    transaction_id: int
    ml_score: float

    transaction: dict            # flag'lenen islemin agent'a gosterilen alanlari (ground truth label YOK)
    history: list[dict]          # ayni karta ait gecmis islemler (ground truth label YOK)
    ground_truth_label: int | None  # yalnizca eval icin; agent prompt'larina asla eklenmez

    findings: list[str]          # investigator'in yapilandirilmis bulgulari
    valid_transaction_ids: list[int]  # context_gatherer'in topladigi gercek ID'ler (citation_guard icin)

    report: str                  # report_writer ciktisi
    citation_issues: list[str]   # citation_guard ciktisi; bos liste = temiz
    revision_count: int          # citation_guard -> report_writer donguyu sayaci

    decision: Literal["block", "allow", "escalate"]
    confidence: float
    decision_rationale: str

    human_decision: Literal["approved", "overridden"] | None
    human_notes: str | None
