"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, CaseSummary } from "@/lib/api";
import { DecisionBadge } from "@/components/DecisionBadge";

export default function CaseListPage() {
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [fetchingDemo, setFetchingDemo] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      setCases(await api.listCases());
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Bilinmeyen hata");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- mount'ta tek seferlik veri cekimi
    load();
  }, []);

  const fetchDemoCases = async () => {
    setFetchingDemo(true);
    try {
      await api.demoSample(3);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Bilinmeyen hata");
    } finally {
      setFetchingDemo(false);
    }
  };

  const pendingCount = cases.filter((c) => c.human_decision === null).length;

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Fraud Review Copilot</h1>
          <p className="text-sm text-gray-500">
            {pendingCount} vaka incelemeni bekliyor · toplam {cases.length} vaka
          </p>
        </div>
        <button
          onClick={fetchDemoCases}
          disabled={fetchingDemo}
          className="rounded-md bg-black px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          {fetchingDemo ? "Getiriliyor..." : "Yeni flag'li işlem getir (demo)"}
        </button>
      </div>

      {error && (
        <div className="mb-4 rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-800">
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-sm text-gray-500">Yükleniyor...</p>
      ) : cases.length === 0 ? (
        <p className="text-sm text-gray-500">Henüz vaka yok — &quot;Yeni flag&apos;li işlem getir&quot; ile başla.</p>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-gray-200">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-left text-xs uppercase text-gray-500">
              <tr>
                <th className="px-4 py-3">Transaction ID</th>
                <th className="px-4 py-3">ML Skoru</th>
                <th className="px-4 py-3">Agent Önerisi</th>
                <th className="px-4 py-3">Güven</th>
                <th className="px-4 py-3">İnsan Kararı</th>
                <th className="px-4 py-3" />
              </tr>
            </thead>
            <tbody>
              {cases.map((c) => (
                <tr key={c.transaction_id} className="border-t border-gray-100">
                  <td className="px-4 py-3 font-mono">{c.transaction_id}</td>
                  <td className="px-4 py-3">{c.ml_score.toFixed(3)}</td>
                  <td className="px-4 py-3">
                    <DecisionBadge decision={c.decision} />
                  </td>
                  <td className="px-4 py-3">{c.confidence != null ? c.confidence.toFixed(2) : "—"}</td>
                  <td className="px-4 py-3">{c.human_decision ?? "beklemede"}</td>
                  <td className="px-4 py-3 text-right">
                    <Link href={`/cases/${c.transaction_id}`} className="text-blue-600 hover:underline">
                      İncele →
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}
