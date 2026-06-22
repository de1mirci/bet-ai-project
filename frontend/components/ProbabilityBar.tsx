type ProbabilityBarProps = {
  homeLabel: string;
  awayLabel: string;
  homeWinProbability: number;
  drawProbability: number;
  awayWinProbability: number;
};

function pct(value: number): number {
  return Math.round(value * 100);
}

export default function ProbabilityBar({
  homeLabel,
  awayLabel,
  homeWinProbability,
  drawProbability,
  awayWinProbability,
}: ProbabilityBarProps) {
  const home = pct(homeWinProbability);
  const draw = pct(drawProbability);
  const away = pct(awayWinProbability);

  return (
    <div
      role="img"
      aria-label={`${homeLabel} kazanma olasılığı yüzde ${home}, beraberlik yüzde ${draw}, ${awayLabel} kazanma olasılığı yüzde ${away}`}
    >
      <div className="flex h-3 w-full overflow-hidden rounded-sm bg-[var(--turf-panel-2)]">
        <div
          className="h-full bg-[var(--score-amber)] motion-safe:transition-[width] motion-safe:duration-700"
          style={{ width: `${home}%` }}
        />
        <div
          className="h-full bg-[var(--grass-muted)] motion-safe:transition-[width] motion-safe:duration-700"
          style={{ width: `${draw}%` }}
        />
        <div
          className="h-full bg-[var(--away-blue)] motion-safe:transition-[width] motion-safe:duration-700"
          style={{ width: `${away}%` }}
        />
      </div>
      <div className="mt-1.5 grid grid-cols-3 font-mono text-[11px] tabular-nums">
        <span className="text-[var(--score-amber)]">1 · {home}%</span>
        <span className="text-center text-[var(--grass-muted)]">X · {draw}%</span>
        <span className="text-right text-[var(--away-blue)]">2 · {away}%</span>
      </div>
    </div>
  );
}
