const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type CaseSummary = {
  transaction_id: number;
  ml_score: number;
  decision: "block" | "allow" | "escalate" | null;
  confidence: number | null;
  human_decision: "approved" | "overridden" | null;
  status?: string;
};

export type CaseDetail = CaseSummary & {
  transaction: Record<string, unknown>;
  history: Record<string, unknown>[];
  findings: string[];
  report: string;
  citation_issues: string[];
  revision_count: number;
  decision_rationale: string;
  human_notes: string | null;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(`${init?.method ?? "GET"} ${path} -> ${res.status}`);
  }
  return res.json();
}

export const api = {
  listCases: () => request<CaseSummary[]>("/cases"),
  getCase: (id: number) => request<CaseDetail>(`/cases/${id}`),
  demoSample: (n: number) => request<CaseSummary[]>(`/cases/demo-sample?n=${n}`, { method: "POST" }),
  submitDecision: (id: number, decision: "approved" | "overridden", notes: string) =>
    request<CaseDetail>(`/cases/${id}/decision`, {
      method: "POST",
      body: JSON.stringify({ decision, notes }),
    }),
};
