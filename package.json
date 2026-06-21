import Link from "next/link";
import MatchCard from "@/components/MatchCard";
import StateMessage from "@/components/StateMessage";
import { ApiError, getMatches, getPredictions, getTeams, type Match, type Team } from "@/lib/api";

export default async function HomePage() {
  let teams: Team[] = [];
  let matches: Match[] = [];
  let predictionCount = 0;
  let error: string | null = null;

  try {
    const [teamsResult, matchesResult, predictionsResult] = await Promise.all([
      getTeams(),
      getMatches(),
      getPredictions(),
    ]);
    teams = teamsResult;
    matches = matchesResult;
    predictionCount = predictionsResult.length;
  } catch (err) {
    error = err instanceof ApiError ? err.message : "Beklenmeyen bir hata oluştu.";
  }

  if (error) {
    return (
      <StateMessage
        title="Backend'e bağlanılamadı"
        description={`${error} Flask sunucusunun (genelde http://localhost:5000) çalıştığından ve NEXT_PUBLIC_API_URL ayarının doğru olduğundan emin ol.`}
      />
    );
  }

  const upcoming = [...matches]
    .filter((m) => m.status === "scheduled")
    .sort((a, b) => new Date(a.match_date).getTime() - new Date(b.match_date).getTime())
    .slice(0, 3);

  return (
    <div className="space-y-8">
      <section>
        <h1 className="font-display text-4xl uppercase tracking-wide text-[var(--chalk)]">
          Skor Tabelası
        </h1>
        <p className="mt-1 font-mono text-xs text-[var(--grass-muted)]">
          Backend&apos;den canlı veri
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Takım" value={teams.length} />
        <StatCard label="Maç" value={matches.length} />
        <StatCard label="Tahmin" value={predictionCount} />
      </section>

      <section>
        <div className="flex items-center justify-between">
          <h2 className="font-display text-xl uppercase text-[var(--chalk)]">Yaklaşan Maçlar</h2>
          <Link
            href="/matches"
            className="font-mono text-[11px] uppercase tracking-widest text-[var(--score-amber)] hover:underline"
          >
            Tümünü gör →
          </Link>
        </div>

        {upcoming.length === 0 ? (
          <div className="mt-3">
            <StateMessage
              title="Planlanmış maç yok"
              description="Henüz status=scheduled bir maç eklenmemiş. Backend üzerinden bir maç oluştur."
            />
          </div>
        ) : (
          <div className="mt-3 grid gap-3">
            {upcoming.map((match) => (
              <MatchCard key={match.id} match={match} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-md border border-[var(--turf-line)] bg-[var(--turf-panel)] p-4">
      <p className="font-display text-3xl text-[var(--score-amber)] tabular-nums">{value}</p>
      <p className="font-mono text-[11px] uppercase tracking-widest text-[var(--grass-muted)]">
        {label}
      </p>
    </div>
  );
}
