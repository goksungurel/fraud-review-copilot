from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.agents.llm import get_llm
from app.agents.state import CaseState

SYSTEM_PROMPT = """Sen bir fraud karar destek asistanisin. Sana bir ML fraud skoru ve
bir inceleme raporu verilecek. Uc secenekten birini onermelisin:
- "block": acik ve guclu kanit var, islemi engelle
- "allow": kanitlar zayif/yok, islem normal gorunuyor
- "escalate": belirsiz, bir insan uzmanin derinlemesine bakmasi gerekiyor

Bu SADECE bir oneridir, otomatik bir aksiyon degildir -- son karari her zaman insan verir.
"""


class DecisionOutput(BaseModel):
    decision: Literal["block", "allow", "escalate"]
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str = Field(description="Kisa (1-2 cumle) gerekce")


def decision(state: CaseState) -> dict:
    llm = get_llm().with_structured_output(DecisionOutput)

    user_prompt = (
        f"ML fraud skoru: {state['ml_score']:.3f}\n\n"
        f"Inceleme raporu:\n{state['report']}"
    )

    result: DecisionOutput = llm.invoke(
        [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt}]
    )
    return {
        "decision": result.decision,
        "confidence": result.confidence,
        "decision_rationale": result.rationale,
    }
