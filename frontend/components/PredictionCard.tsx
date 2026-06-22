import ProbabilityBar from "@/components/ProbabilityBar";
import type { PredictionWithMatch } from "@/lib/api";
import { formatMatchDateTime } from "@/lib/format";

export default function PredictionCard({ prediction }: { prediction: PredictionWithMatch }) {
  const match = prediction.match;

  return (
    <div className="rounded-md border border-[var(--turf-line)] bg-[var(--turf-panel)] p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="font-mono text-[11px] uppercase tracking-widest text-[var(--grass-muted)]">
          {match ? formatMatchDateTime(match.match_date) : "Maç bilgisi yok"}
        </span>
        <span className="font-mono text-[11px] uppercase tracking-widest text-[var(--grass-muted)]">
          {prediction.model_name}
          {prediction.model_version ? ` ${prediction.model_version}` : ""}
        </span>
      </div>

      <div className="mt-2 flex items-center gap-3">
        <span className="flex-1 font-display text-xl uppercase text-[var(--chalk)]">
          {match?.home_team ?? "Bilinmeyen takım"}
        </span>
        <span className="shrink-0 font-mono text-sm text-[var(--grass-muted)]">vs</span>
        <span className="flex-1 text-right font-display text-xl uppercase text-[var(--chalk)]">
          {match?.away_team ?? "Bilinmeyen takım"}
        </span>
      </div>

      <div className="mt-4">
        <ProbabilityBar
          homeLabel={match?.home_team ?? "Ev"}
          awayLabel={match?.away_team ?? "Dep"}
          homeWinProbability={prediction.home_win_probability}
          drawProbability={prediction.draw_probability}
          awayWinProbability={prediction.away_win_probability}
        />
      </div>

      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 font-mono text-[11px] text-[var(--grass-muted)]">
        <span>
          Beklenen skor:{" "}
          <span className="text-[var(--chalk)] tabular-nums">
            {prediction.predicted_home_score?.toFixed(1) ?? "–"} –{" "}
            {prediction.predicted_away_score?.toFixed(1) ?? "–"}
          </span>
        </span>
        {prediction.confidence_score != null && (
          <span>
            Güven:{" "}
            <span className="text-[var(--chalk)] tabular-nums">
              %{Math.round(prediction.confidence_score * 100)}
            </span>
          </span>
        )}
      </div>
    </div>
  );
}
