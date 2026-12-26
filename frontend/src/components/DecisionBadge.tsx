const STYLES: Record<string, string> = {
  block: "bg-red-100 text-red-800 border-red-300",
  allow: "bg-green-100 text-green-800 border-green-300",
  escalate: "bg-amber-100 text-amber-800 border-amber-300",
};

export function DecisionBadge({ decision }: { decision: string | null | undefined }) {
  if (!decision) {
    return (
      <span className="inline-block rounded-full border px-2 py-0.5 text-xs font-medium text-gray-500 border-gray-300">
        beklemede
      </span>
    );
  }
  return (
    <span
      className={`inline-block rounded-full border px-2 py-0.5 text-xs font-medium ${STYLES[decision] ?? "bg-gray-100 text-gray-800 border-gray-300"}`}
    >
      {decision}
    </span>
  );
}
