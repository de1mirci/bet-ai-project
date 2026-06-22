import Link from "next/link";
import MatchCard from "@/components/MatchCard";
import StateMessage from "@/components/StateMessage";
import { ApiError, getMatches, type Match } from "@/lib/api";

const STATUS_FILTERS = [
  { value: "", label: "Tümü" },
  { value: "scheduled", label: "Planlandı" },
  { value: "live", label: "Canlı" },
  { value: "finished", label: "Bitti" },
  { value: "postponed", label: "Ertelendi" },
];

export default async function MatchesPage({
  searchParams,
}: {
  searchParams: Promise<{ status?: string }>;
}) {
  const { status } = await searchParams;

  let matches: Match[] = [];
  let error: string | null = null;

  try {
    matches = await getMatches(status ? { status } : undefined);
  } catch (err) {
    error = err instanceof ApiError ? err.message : "Beklenmeyen bir hata oluştu.";
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-3xl uppercase tracking-wide text-[var(--chalk)]">Maçlar</h1>
        <p className="mt-1 font-mono text-xs text-[var(--grass-muted)]">
          Backend&apos;deki tüm maçlar, durum bazlı filtrelenebilir.
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {STATUS_FILTERS.map((filter) => {
          const isActive = (status ?? "") === filter.value;
          const href = filter.value ? `/matches?status=${filter.value}` : "/matches";
          return (
            <Link
              key={filter.value || "all"}
              href={href}
              className={`rounded-full border px-3 py-1 font-mono text-[11px] uppercase tracking-widest transition-colors ${
                isActive
                  ? "border-[var(--score-amber)] bg-[var(--score-amber)] text-[var(--pitch-black)]"
                  : "border-[var(--turf-line)] text-[var(--grass-muted)] hover:text-[var(--chalk)]"
              }`}
            >
              {filter.label}
            </Link>
          );
        })}
      </div>

      {error ? (
        <StateMessage
          title="Maçlar yüklenemedi"
          description={`${error} Flask sunucusunun çalıştığından emin ol.`}
        />
      ) : matches.length === 0 ? (
        <StateMessage
          title="Maç bulunamadı"
          description="Bu filtreye uyan maç yok. Backend üzerinden yeni bir maç ekleyebilirsin."
        />
      ) : (
        <div className="grid gap-3">
          {matches.map((match) => (
            <MatchCard key={match.id} match={match} />
          ))}
        </div>
      )}
    </div>
  );
}
