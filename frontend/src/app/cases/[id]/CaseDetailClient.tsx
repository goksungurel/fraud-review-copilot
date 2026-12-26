"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, CaseDetail } from "@/lib/api";
import { DecisionBadge } from "@/components/DecisionBadge";

export function CaseDetailClient({ transactionId }: { transactionId: number }) {
  const [caseData, setCaseData] = useState<CaseDetail | null>(null);
  const [notes, setNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    try {
      setCaseData(await api.getCase(transactionId));
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Bilinmeyen hata");
    }
  };

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- id degisince tek seferlik veri cekimi
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [transactionId]);

  const submit = async (decision: "approved" | "overridden") => {
    setSubmitting(true);
    try {
      await api.submitDecision(transactionId, decision, notes);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Bilinmeyen hata");
    } finally {
      setSubmitting(false);
    }
  };

  if (error) {
    return (
      <main className="mx-auto max-w-3xl px-6 py-10">
        <Link href="/" className="text-sm text-blue-600 hover:underline">
          ← Vaka listesi
        </Link>
        <p className="mt-6 text-sm text-red-700">{error}</p>
      </main>
    );
  }

  if (!caseData) {
    return (
      <main className="mx-auto max-w-3xl px-6 py-10">
        <p className="text-sm text-gray-500">Yükleniyor...</p>
      </main>
    );
  }

  const isPending = caseData.human_decision === null;

  return (
    <main className="mx-auto max-w-3xl px-6 py-10">
      <Link href="/" className="text-sm text-blue-600 hover:underline">
        ← Vaka listesi
      </Link>

      <div className="mt-4 mb-6 flex items-center justify-between">
        <h1 className="font-mono text-xl font-semibold">TransactionID {caseData.transaction_id}</h1>
        <DecisionBadge decision={caseData.decision} />
      </div>

      <section className="mb-6 grid grid-cols-3 gap-4 text-sm">
        <div className="rounded-md border border-gray-200 p-3">
          <div className="text-xs text-gray-500">ML Fraud Skoru</div>
          <div className="text-lg font-semibold">{caseData.ml_score.toFixed(3)}</div>
        </div>
        <div className="rounded-md border border-gray-200 p-3">
          <div className="text-xs text-gray-500">Agent Güveni</div>
          <div className="text-lg font-semibold">{caseData.confidence?.toFixed(2) ?? "—"}</div>
        </div>
        <div className="rounded-md border border-gray-200 p-3">
          <div className="text-xs text-gray-500">Citation Guard</div>
          <div className="text-lg font-semibold">
            {caseData.citation_issues.length === 0 ? "✅ temiz" : `⚠️ ${caseData.citation_issues.length} sorun`}
          </div>
        </div>
      </section>

      <section className="mb-6">
        <h2 className="mb-2 text-sm font-semibold text-gray-700">İnceleme Raporu</h2>
        <p className="whitespace-pre-wrap rounded-md border border-gray-200 bg-gray-50 p-4 text-sm leading-relaxed">
          {caseData.report}
        </p>
      </section>

      <section className="mb-6">
        <h2 className="mb-2 text-sm font-semibold text-gray-700">Investigator Bulguları</h2>
        <ul className="list-disc space-y-1 pl-5 text-sm text-gray-700">
          {caseData.findings.map((f, i) => (
            <li key={i}>{f}</li>
          ))}
        </ul>
      </section>

      <section className="mb-6">
        <h2 className="mb-2 text-sm font-semibold text-gray-700">Agent Gerekçesi</h2>
        <p className="text-sm text-gray-700">{caseData.decision_rationale}</p>
      </section>

      {caseData.citation_issues.length > 0 && (
        <section className="mb-6 rounded-md border border-amber-300 bg-amber-50 p-4">
          <h2 className="mb-2 text-sm font-semibold text-amber-800">Citation Guard Uyarıları</h2>
          <ul className="list-disc space-y-1 pl-5 text-sm text-amber-800">
            {caseData.citation_issues.map((issue, i) => (
              <li key={i}>{issue}</li>
            ))}
          </ul>
        </section>
      )}

      <section className="mb-6">
        <h2 className="mb-2 text-sm font-semibold text-gray-700">
          Gecmis İşlemler (aynı kart, en fazla 10)
        </h2>
        <div className="overflow-x-auto rounded-md border border-gray-200">
          <table className="w-full text-xs">
            <thead className="bg-gray-50 text-left text-gray-500">
              <tr>
                <th className="px-3 py-2">TransactionID</th>
                <th className="px-3 py-2">Tutar</th>
                <th className="px-3 py-2">Ürün</th>
                <th className="px-3 py-2">Email Domain</th>
              </tr>
            </thead>
            <tbody>
              {caseData.history.map((h) => (
                <tr key={String(h.TransactionID)} className="border-t border-gray-100">
                  <td className="px-3 py-2 font-mono">{String(h.TransactionID)}</td>
                  <td className="px-3 py-2">{String(h.TransactionAmt)}</td>
                  <td className="px-3 py-2">{String(h.ProductCD)}</td>
                  <td className="px-3 py-2">{String(h.P_emaildomain)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="rounded-md border border-gray-200 p-4">
        <h2 className="mb-3 text-sm font-semibold text-gray-700">İnsan Kararı</h2>
        {isPending ? (
          <>
            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Not ekle (opsiyonel)..."
              className="mb-3 w-full rounded-md border border-gray-300 p-2 text-sm"
              rows={2}
            />
            <div className="flex gap-3">
              <button
                onClick={() => submit("approved")}
                disabled={submitting}
                className="rounded-md bg-black px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
              >
                Agent önerisini onayla
              </button>
              <button
                onClick={() => submit("overridden")}
                disabled={submitting}
                className="rounded-md border border-gray-400 px-4 py-2 text-sm font-medium disabled:opacity-50"
              >
                Override et
              </button>
            </div>
          </>
        ) : (
          <p className="text-sm text-gray-700">
            Karar: <strong>{caseData.human_decision}</strong>
            {caseData.human_notes && <> — {caseData.human_notes}</>}
          </p>
        )}
      </section>
    </main>
  );
}
