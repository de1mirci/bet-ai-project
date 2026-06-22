import PredictionCard from "@/components/PredictionCard";
import StateMessage from "@/components/StateMessage";
import { ApiError, getPredictionsWithMatches, type PredictionWithMatch } from "@/lib/api";

export default async function PredictionsPage() {
  let predictions: PredictionWithMatch[] = [];
  let error: string | null = null;

  try {
    predictions = await getPredictionsWithMatches();
  } catch (err) {
    error = err instanceof ApiError ? err.message : "Beklenmeyen bir hata oluştu.";
  }

  if (error) {
    return (
      <StateMessage
        title="Tahminler yüklenemedi"
        description={`${error} Flask sunucusunun çalıştığından emin ol.`}
      />
    );
  }

  if (predictions.length === 0) {
    return (
      <StateMessage
        title="Henüz tahmin yok"
        description="ai-core/run_prediction.py --match-id <id> çalıştırarak ilk tahminini üretebilirsin."
      />
    );
  }

  const sorted = [...predictions].sort(
    (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-3xl uppercase tracking-wide text-[var(--chalk)]">
          Tahminler
        </h1>
        <p className="mt-1 font-mono text-xs text-[var(--grass-muted)]">
          AI modelinin ürettiği en güncel tahminler, en yeniden eskiye.
        </p>
      </div>

      <div className="grid gap-4">
        {sorted.map((prediction) => (
          <PredictionCard key={prediction.id} prediction={prediction} />
        ))}
      </div>
    </div>
  );
}
