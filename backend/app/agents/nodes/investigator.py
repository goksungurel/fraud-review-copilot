from __future__ import annotations

import json

from pydantic import BaseModel, Field

from app.agents.llm import get_llm
from app.agents.state import CaseState

SYSTEM_PROMPT = """Sen bir fraud operasyon ekibi icin calisan bir islem inceleme asistanisin.
Sana flag'lenmis bir islem ve ayni karta ait gecmis islemler verilecek.
Gorevin: ML modelinin bu islemi neden supheli bulmus olabilecegini, SADECE sana verilen
verideki somut alanlara dayanarak arastirmak.

Kurallar:
- Her bulguda hangi TransactionID'ye ve hangi alana(lara) dayandigini acikca belirt.
- Veride olmayan hicbir bilgiyi uydurma (ornegin musterinin adi, telefon numarasi gibi
  bu veri setinde olmayan alanlar).
- Gecmis islem yoksa bunu acikca belirt, yokluktan dolayi zayif bir sinyal oldugunu soyle.
- Tutar sicramasi, cihaz/email degisikligi, urun kategorisi degisikligi, cok kisa surede
  ard arda islem (velocity) gibi somut desenlere odaklan.
"""


class InvestigatorOutput(BaseModel):
    findings: list[str] = Field(description="Her biri en az bir TransactionID'ye referans veren, somut bulgu listesi")


def investigator(state: CaseState) -> dict:
    llm = get_llm().with_structured_output(InvestigatorOutput)

    user_prompt = (
        f"Flag'lenen islem (ML fraud skoru: {state['ml_score']:.3f}):\n"
        f"{json.dumps(state['transaction'], default=str, ensure_ascii=False, indent=2)}\n\n"
        f"Ayni karta ait gecmis islemler (en yeniden en eskiye, en fazla 10 adet):\n"
        f"{json.dumps(state['history'], default=str, ensure_ascii=False, indent=2)}"
    )

    result: InvestigatorOutput = llm.invoke(
        [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt}]
    )
    return {"findings": result.findings}
