const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:5000/api";

export type Team = {
  id: number;
  name: string;
  short_code: string | null;
  country: string | null;
  league: string | null;
  founded_year: number | null;
  logo_url: string | null;
};

export type MatchStatus = "scheduled" | "live" | "finished" | "postponed";

export type Match = {
  id: number;
  home_team_id: number;
  away_team_id: number;
  home_team: string | null;
  away_team: string | null;
  league: string | null;
  season: string | null;
  match_date: string;
  status: MatchStatus;
  home_score: number | null;
  away_score: number | null;
};

export type Prediction = {
  id: number;
  match_id: number;
  model_name: string;
  model_version: string | null;
  home_win_probability: number;
  draw_probability: number;
  away_win_probability: number;
  predicted_home_score: number | null;
  predicted_away_score: number | null;
  confidence_score: number | null;
  created_at: string;
};

export type PredictionWithMatch = Prediction & { match: Match | null };

export class ApiError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function apiGet<T>(path: string): Promise<T> {
  let response: Response;

  try {
    // Backend her zaman canlı veri döndürsün diye cache devre dışı.
    response = await fetch(`${API_BASE_URL}${path}`, { cache: "no-store" });
  } catch {
    throw new ApiError(
      `Backend'e ulaşılamadı (${API_BASE_URL}). Flask sunucusunun çalıştığından emin ol.`
    );
  }

  if (!response.ok) {
    throw new ApiError(`API isteği başarısız: ${path} → HTTP ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export async function getTeams(): Promise<Team[]> {
  return apiGet<Team[]>("/teams/");
}

export async function getMatches(params?: {
  status?: string;
  league?: string;
  team_id?: number;
}): Promise<Match[]> {
  const search = new URLSearchParams();
  if (params?.status) search.set("status", params.status);
  if (params?.league) search.set("league", params.league);
  if (params?.team_id) search.set("team_id", String(params.team_id));

  const qs = search.toString();
  return apiGet<Match[]>(`/matches/${qs ? `?${qs}` : ""}`);
}

export async function getMatch(id: number): Promise<Match> {
  return apiGet<Match>(`/matches/${id}`);
}

export async function getPredictions(matchId?: number): Promise<Prediction[]> {
  const qs = matchId ? `?match_id=${matchId}` : "";
  return apiGet<Prediction[]>(`/predictions/${qs}`);
}

/**
 * Tahminleri, ait oldukları maç bilgisiyle (takım adları, tarih vb.) birleştirir.
 * Backend'in Prediction.to_dict() çıktısı sadece match_id veriyor; eşleştirmeyi
 * burada yapıyoruz ki backend'e dokunmamıza gerek kalmasın.
 */
export async function getPredictionsWithMatches(): Promise<PredictionWithMatch[]> {
  const [predictions, matches] = await Promise.all([getPredictions(), getMatches()]);
  const matchById = new Map(matches.map((m) => [m.id, m]));

  return predictions.map((prediction) => ({
    ...prediction,
    match: matchById.get(prediction.match_id) ?? null,
  }));
}
