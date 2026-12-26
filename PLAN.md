# Fraud Review Copilot — Portfolyo Projesi Planı

## Context

Göksun, 4. sınıf yazılım mühendisliği öğrencisi, mülakatlarda anlatabileceği ve production'a alınabilecek bir ML/AI multi-agent portfolyo projesi istiyor. Mevcut projeleri (Smart Travel Concierge — tüketici odaklı seyahat planlama; TÜBİTAK otel sürdürülebilirlik projesi — akademik) tüketici/akademik eksende; bu proje bilinçli olarak **enterprise/fintech** eksenine ve **klasik ML + LLM agent hibriti**ne kayıyor, çünkü "sadece prompt yazıyorum" algısını kırıp sistem tasarımı derinliği gösteriyor.

**Seçilen yön:** Dolandırıcılık (fraud) işlem inceleme kopilotu — klasik ML anomali/skor modeli flag koyar, LangGraph tabanlı multi-agent sistem flag'lenen işlemi araştırıp kanıta dayalı bir inceleme raporu yazar, insan (reviewer) onaylar/reddeder. Gerçek problem: fraud operasyon ekiplerinin her flag'i manuel, yavaş ve tutarsız şekilde incelemesi.

**Kapsam kararları (kullanıcıyla netleşti):**
- Zaman bütçesi: 2–3 ay, derinlemesine (gözlemlenebilirlik + audit log + CI/CD dahil)
- Stack: LangGraph + **Gemini 2.0 Flash** (Smart Travel Concierge'de kullanılan pattern'lerin üzerine derinleşme — state machine, `interrupt_before` human-in-loop; checkpointer artık `PostgresSaver`, bkz. Hafta 6-7 güncellemesi). Not: plan başlangıcında Claude öngörülmüştü, ancak ücretsiz/düşük maliyetli geliştirme için Gemini'ye geçildi (Smart Travel Concierge'de zaten kullanılan, ücretsiz tier'ı olan bir model).
- Veri: IEEE-CIS Fraud Detection (Kaggle) açık kaynak gerçek veri seti — Credit Card Fraud Detection (PCA'li) setine göre tercih edildi çünkü card tipi, device info, email domain, ürün kategorisi gibi **insan-okunabilir** ham alanlar içeriyor; agent'ların doğal dilde kanıta dayalı araştırma yapabilmesi için bu şart (PCA'li set anonimleştirilmiş sayısal bileşenler olduğu için LLM'in "neden şüpheli" diye akıl yürütmesine uygun değil).

## Mimari

### Katman 1 — Klasik ML (offline train, API ile serve)
- IEEE-CIS verisi üzerinde feature engineering (transaction amount, card1-6, addr1/2, dist1/2, email domain eşleşmesi, C/D/V kolonları, zaman bazlı velocity feature'ları)
- LightGBM/XGBoost binary classifier, class imbalance için class-weight/SMOTE
- Metrik: AUC-PR (imbalanced veri için accuracy yerine), recall@precision eşik tablosu
- Bu katman "dedektör": eşik üstü işlemleri flag'ler, agent katmanına **sadece flag'lenenler** gider (maliyet kontrolü — her işlemi LLM'e göndermemek önemli bir tasarım kararı ve mülakat konusu)

### Katman 2 — Agent Pipeline (LangGraph, flag'lenen işlem başına tetiklenir)
State machine (Smart Travel Concierge'deki `TravelState` / `graph.py` pattern'inin fraud'a uyarlanmış hali):

1. `context_gatherer` — flag'lenen işlemle ilişkili geçmiş işlemleri (aynı card/user/device/email) DB'den çeker
2. `investigator` — toplanan bağlamda anomali akıl yürütür (geo uyuşmazlığı, hız/velocity, yeni cihaz, tutar sapması); tool-use ile ek sorgu atabilir (örn. "bu kart için son 10 işlemi getir")
3. `report_writer` — bulguları, hangi işlem/alanın şüpheyi tetiklediğini **açıkça referans vererek** doğal dilde bir inceleme raporuna çevirir
4. `citation_guard` — kritik güvenlik adımı: rapor sadece `context_gatherer`'ın topladığı gerçek işlem ID'lerine/alanlara mı referans veriyor, yoksa halüsinasyon mu var — otomatik kontrol (basit regex/ID eşleştirme + gerekirse ikinci bir LLM "critic" çağrısı)
5. `decision` — block/allow/escalate önerisi + güven skoru (öneri, otomatik aksiyon DEĞİL)
6. `human_review` — `interrupt_before` ile insana sunum; reviewer onaylar/override eder, karar DB'ye audit log olarak yazılır

Max tool-call/iterasyon limiti (Travel Concierge'deki `constraint_checker`'ın max-3-döngü pattern'i gibi) — runaway agent loop'a karşı guardrail.

### Evals (mülakatta en çok soru alacak kısım)
- ML metrikleri: AUC-PR, precision/recall tablosu
- Agent eval seti: elle küre edilmiş ~30-50 vaka, her biri için "doğru" karar + referans bulgular
  - Agreement rate: agent önerisi vs ground-truth karar
  - Citation accuracy: rapordaki her referansın gerçek veride var olup olmadığı (hallucination oranı → hedef %0)
  - Review-time proxy: "ML-only flag → insan sıfırdan inceler" baseline'a karşı "agent rapor taslağı hazır → insan onaylar" senaryosunda tahmini süre kazancı

### Production parçaları
- Backend: FastAPI (`/cases`, `/cases/:id`, `/cases/:id/decision`), async agent çalıştırma
- DB: Postgres (Neon/Supabase) — işlemler, case'ler, audit log
- Frontend: Next.js reviewer dashboard — case listesi, case detayında agent raporu + kanıt, onay/override butonu, geçmiş kararlar
- Observability: LangSmith veya yapılandırılmış loglama — case başına latency + token maliyeti; basit maliyet dashboard'u
- Deploy: Docker + GitHub Actions CI (lint/test/build) + Railway/Render (backend) + Vercel (frontend)

## Dosya Yapısı

```
fraud_review_copilot/
  ml/
    notebooks/eda.ipynb
    features.py
    train.py              # LightGBM eğitimi + AUC-PR raporu
    scorer.py              # eğitilmiş modeli yükleyip skor üretir
  backend/app/
    agents/state.py         # CaseState TypedDict
    agents/graph.py         # StateGraph + interrupt_before + MemorySaver
    agents/nodes/            # context_gatherer, investigator, report_writer, citation_guard, decision, human_review
    api/routes/cases.py
    core/config.py
  frontend/src/app/          # reviewer dashboard
  evals/
    cases.jsonl              # küre edilmiş ground-truth vaka seti
    run_eval.py              # agreement rate + citation accuracy raporu
  data/                       # IEEE-CIS csv (gitignore + indirme scripti)
  docker-compose.yml
  .github/workflows/ci.yml
```

## 2–3 Aylık Yol Haritası

- **Hafta 1-2:** Veri + EDA + LightGBM baseline model, AUC-PR raporu
- **Hafta 3-5:** LangGraph agent pipeline (5 node) + citation_guard + ilk eval seti kürasyonu
- **Hafta 6-7:** Reviewer dashboard (Next.js) + Postgres entegrasyonu + audit log
- **Hafta 8-9:** Observability/maliyet dashboard + guardrail sertleştirme + eval raporu (agreement rate, hallucination oranı)
- **Hafta 10-12:** Docker + CI/CD + hosting'e deploy, README + demo video + mülakat anlatım notu ("neden hibrit ML+LLM", "nasıl halüsinasyonu engelledim", "maliyet/latency nasıl kontrol altında")

## Doğrulama (bitince nasıl test edilir)

1. `ml/train.py` çalıştırılır → AUC-PR ve precision/recall tablosu üretilir, baseline'ın makul olduğu doğrulanır
2. Örnek bir flag'lenmiş işlem agent pipeline'ından uçtan uca geçirilir → üretilen raporun yalnızca gerçek context'teki işlem ID'lerine referans verdiği (citation_guard log'u) gözlemlenir
3. `evals/run_eval.py` küre edilmiş vaka setinde çalıştırılır → agreement rate ve hallucination oranı raporlanır (hedef: hallucination %0'a yakın)
4. Reviewer dashboard'da bir case açılıp onay/override akışı uçtan uca denenir, audit log'a yazıldığı Postgres'ten kontrol edilir
5. Docker Compose ile tüm sistem lokal ayağa kaldırılır, sonra CI pipeline'ının (lint/test/build) yeşil geçtiği doğrulanır
