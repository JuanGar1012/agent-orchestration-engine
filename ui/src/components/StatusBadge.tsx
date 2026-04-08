const statusStyles: Record<string, string> = {
  pending: "bg-slate/10 text-slate",
  running: "bg-sand text-ink",
  waiting_approval: "bg-ember/15 text-ember",
  completed: "bg-pine/15 text-pine",
  failed: "bg-red-100 text-red-700",
  approved: "bg-pine/15 text-pine",
  rejected: "bg-red-100 text-red-700",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-[0.2em] ${statusStyles[status] ?? "bg-slate/10 text-slate"}`}>
      {status.replace("_", " ")}
    </span>
  );
}

