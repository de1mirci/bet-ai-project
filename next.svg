import type { MatchStatus } from "@/lib/api";

const STATUS_CONFIG: Record<MatchStatus, { label: string; className: string }> = {
  scheduled: {
    label: "Planlandı",
    className: "border-[var(--turf-line)] text-[var(--grass-muted)]",
  },
  live: {
    label: "Canlı",
    className: "border-transparent bg-[var(--score-amber)] text-[var(--pitch-black)]",
  },
  finished: {
    label: "Bitti",
    className: "border-[var(--turf-line)] bg-[var(--turf-panel-2)] text-[var(--chalk)]",
  },
  postponed: {
    label: "Ertelendi",
    className: "border-[var(--danger)] text-[var(--danger)]",
  },
};

export default function StatusPill({ status }: { status: MatchStatus | string }) {
  const config =
    STATUS_CONFIG[status as MatchStatus] ?? {
      label: status,
      className: "border-[var(--turf-line)] text-[var(--grass-muted)]",
    };

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[10px] uppercase tracking-widest ${config.className}`}
    >
      {status === "live" && (
        <span
          className="h-1.5 w-1.5 rounded-full bg-[var(--pitch-black)] motion-safe:animate-pulse"
          aria-hidden
        />
      )}
      {config.label}
    </span>
  );
}
