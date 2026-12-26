# Fraud Review Copilot

Hibrit ML + LLM multi-agent sistemi: klasik bir anomali/skor modeli şüpheli işlemleri flag'ler,
LangGraph tabanlı bir agent pipeline flag'lenen her işlemi araştırıp kanıta dayalı bir inceleme
raporu yazar, insan (reviewer) son kararı onaylar/reddeder.

## Neden bu proje

Fraud operasyon ekipleri her flag'lenen işlemi manuel olarak inceler — yavaş ve tutarsız.
Bu sistem, sadece "LLM her şeyi otomatik yapsın" demek yerine:

- **Maliyet kontrolü:** LLM yalnızca ML modelinin flag'lediği işlemlere çağrılır, her işlem için değil.
- **Halüsinasyon kontrolü:** Rapor yalnızca gerçek işlem verisine referans verir; `citation_guard` adımı bunu doğrular.
- **İnsan son kararı verir:** Agent öneri üretir, otomatik aksiyon almaz (`interrupt_before`).

## Mimari

```
İşlem --> [ML skor modeli] --flag--> [context_gatherer] --> [investigator] --> [report_writer]
                                                                                      |
                                                                                      v
                                                        [human_review] <-- [decision] <-- [citation_guard]
```

Detaylı mimari ve yol haritası: `PLAN.md`

## Dizin yapısı

```
ml/            # LightGBM baseline model, feature engineering, EDA
backend/app/   # FastAPI + LangGraph agent pipeline
frontend/      # Next.js reviewer dashboard
evals/         # Küre edilmiş ground-truth vaka seti + eval runner
data/          # IEEE-CIS Fraud Detection (gitignored, bkz. data/README.md)
```

## Veri seti

[IEEE-CIS Fraud Detection](https://www.kaggle.com/c/ieee-fraud-detection) (Kaggle) — kurulum için `data/README.md`.
