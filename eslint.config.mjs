import StatusPill from "@/components/StatusPill";
import type { Match } from "@/lib/api";
import { formatMatchDateTime } from "@/lib/format";

export default function MatchCard({ match }: { match: Match }) {
  const isFinished = match.status === "finished";

  return (
    <div className="rounded-md border border-[var(--turf-line)] bg-[var(--turf-panel)] p-4">
      <div className="flex items-center justify-between gap-3">
        <span className="font-mono text-[11px] uppercase tracking-widest text-[var(--grass-muted)]">
          {match.league ?? "Lig belirtilmedi"}
          {match.season ? ` · ${match.season}` : ""}
        </span>
        <StatusPill status={match.status} />
      </div>

      <div className="mt-3 flex items-center gap-3">
        <span className="flex-1 font-display text-xl uppercase text-[var(--chalk)]">
          {match.home_team ?? "?"}
        </span>
        <span className="shrink-0 font-mono text-sm text-[var(--grass-muted)] tabular-nums">
          {isFinished ? `${match.home_score} – ${match.away_score}` : "vs"}
        </span>
        <span className="flex-1 text-right font-display text-xl uppercase text-[var(--chalk)]">
          {match.away_team ?? "?"}
        </span>
      </div>

      <p className="mt-2 font-mono text-[11px] text-[var(--grass-muted)]">
        {formatMatchDateTime(match.match_date)}
      </p>
    </div>
  );
}
