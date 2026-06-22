"""
Basit bir Poisson-tabanlı gol beklentisi modeli.

Mantık (Maher, 1982 tarzı basitleştirilmiş "attack/defense strength" modeli):
- Her takımın ev sahibi ve deplasman olarak hücum/savunma gücü, lig ortalamasına
  göre normalize edilir.
- İki takım arasındaki beklenen gol sayısı (lambda), bu güçlerin çarpımıyla bulunur.
- Poisson dağılımı kullanılarak olası skorların olasılıkları hesaplanır;
  bunlardan ev sahibi galibiyeti / beraberlik / deplasman galibiyeti olasılıkları
  toplanarak çıkarılır.

Bu, spor analitiğinde yaygın kullanılan, basit ve yorumlanabilir bir baseline
modeldir. XGBoost gibi "kara kutu" modellere geçmeden önce iyi bir referans
noktasıdır — ileride onu bu modelin ürettiği olasılıklarla karşılaştırarak
gerçekten daha iyi olup olmadığını ölçebilirsin.

Bağımlılık yok (numpy/scipy gerekmiyor) — sadece standart kütüphane.
"""

import math
from dataclasses import dataclass


@dataclass
class TeamStrength:
    name: str
    home_attack: float = 1.0
    home_defense: float = 1.0
    away_attack: float = 1.0
    away_defense: float = 1.0


class PoissonGoalModel:
    MAX_GOALS = 10  # olasılık matrisi için üst sınır (0..10 gol aralığı yeterli)

    def __init__(self):
        self.league_avg_home_goals = 1.4
        self.league_avg_away_goals = 1.1
        self.team_strengths: dict[str, TeamStrength] = {}
        self._is_fitted = False

    def fit(self, finished_matches: list[dict]) -> None:
        """
        finished_matches: her biri şu alanları içeren dict listesi:
            {"home_team": str, "away_team": str, "home_score": int, "away_score": int}

        Not: Backend'deki Match.to_dict() çıktısıyla doğrudan uyumlu — sadece
        status == 'finished' olan ve skoru dolu olan maçları geçirmen gerekiyor
        (run_prediction.py bunu zaten filtreliyor).
        """
        if not finished_matches:
            raise ValueError("Model eğitmek için en az bir tamamlanmış maç verisi gerekiyor")

        n = len(finished_matches)
        self.league_avg_home_goals = sum(m["home_score"] for m in finished_matches) / n
        self.league_avg_away_goals = sum(m["away_score"] for m in finished_matches) / n

        teams = {m["home_team"] for m in finished_matches} | {m["away_team"] for m in finished_matches}

        for team in teams:
            home_matches = [m for m in finished_matches if m["home_team"] == team]
            away_matches = [m for m in finished_matches if m["away_team"] == team]

            home_scored_avg = (
                sum(m["home_score"] for m in home_matches) / len(home_matches)
                if home_matches else self.league_avg_home_goals
            )
            home_conceded_avg = (
                sum(m["away_score"] for m in home_matches) / len(home_matches)
                if home_matches else self.league_avg_away_goals
            )
            away_scored_avg = (
                sum(m["away_score"] for m in away_matches) / len(away_matches)
                if away_matches else self.league_avg_away_goals
            )
            away_conceded_avg = (
                sum(m["home_score"] for m in away_matches) / len(away_matches)
                if away_matches else self.league_avg_home_goals
            )

            self.team_strengths[team] = TeamStrength(
                name=team,
                home_attack=home_scored_avg / self.league_avg_home_goals,
                home_defense=home_conceded_avg / self.league_avg_away_goals,
                away_attack=away_scored_avg / self.league_avg_away_goals,
                away_defense=away_conceded_avg / self.league_avg_home_goals,
            )

        self._is_fitted = True

    @staticmethod
    def _poisson_pmf(k: int, lam: float) -> float:
        return (lam ** k) * math.exp(-lam) / math.factorial(k)

    def predict(self, home_team: str, away_team: str) -> dict:
        if not self._is_fitted:
            raise RuntimeError("Tahmin üretmeden önce fit() çağrılmalı")

        home = self.team_strengths.get(home_team)
        away = self.team_strengths.get(away_team)
        if home is None or away is None:
            raise ValueError(
                f"Takım verisi eksik: '{home_team}' veya '{away_team}' fit edilen veride yok"
            )

        lambda_home = self.league_avg_home_goals * home.home_attack * away.away_defense
        lambda_away = self.league_avg_away_goals * away.away_attack * home.home_defense

        home_win = draw = away_win = 0.0
        best_score, best_prob = (0, 0), -1.0

        for i in range(self.MAX_GOALS + 1):
            p_i = self._poisson_pmf(i, lambda_home)
            for j in range(self.MAX_GOALS + 1):
                p = p_i * self._poisson_pmf(j, lambda_away)

                if p > best_prob:
                    best_prob, best_score = p, (i, j)

                if i > j:
                    home_win += p
                elif i == j:
                    draw += p
                else:
                    away_win += p

        # Sonlu MAX_GOALS nedeniyle oluşan küçük yuvarlama farkını normalize et
        total = home_win + draw + away_win
        home_win, draw, away_win = home_win / total, draw / total, away_win / total

        return {
            "home_team": home_team,
            "away_team": away_team,
            "expected_home_goals": round(lambda_home, 3),
            "expected_away_goals": round(lambda_away, 3),
            "home_win_probability": round(home_win, 4),
            "draw_probability": round(draw, 4),
            "away_win_probability": round(away_win, 4),
            "most_likely_score": f"{best_score[0]}-{best_score[1]}",
            "confidence_score": round(max(home_win, draw, away_win), 4),
        }


def _self_test():
    """
    API/DB'ye hiç ihtiyaç duymadan modelin matematiğini doğrulamak için
    sentetik (tamamen kurgusal) veriyle çalışır: `python poisson_model.py`
    """
    print("Sentetik veriyle self-test çalışıyor (gerçek maç verisi değildir)...\n")

    # Kurgusal: "Güçlü FK" sistematik olarak çok gol atıp az gol yiyor,
    # "Zayıf SK" tam tersi. Model bunu doğru şekilde yakalamalı.
    synthetic_matches = []
    sample_results = [
        ("Güçlü FK", "Zayıf SK", 3, 0),
        ("Zayıf SK", "Güçlü FK", 0, 2),
        ("Güçlü FK", "Orta GK", 2, 1),
        ("Orta GK", "Güçlü FK", 1, 2),
        ("Zayıf SK", "Orta GK", 0, 1),
        ("Orta GK", "Zayıf SK", 2, 0),
        ("Güçlü FK", "Zayıf SK", 4, 1),
        ("Orta GK", "Güçlü FK", 0, 3),
        ("Zayıf SK", "Güçlü FK", 1, 3),
        ("Orta GK", "Zayıf SK", 1, 1),
    ]
    for home, away, hs, as_ in sample_results:
        synthetic_matches.append({"home_team": home, "away_team": away, "home_score": hs, "away_score": as_})

    model = PoissonGoalModel()
    model.fit(synthetic_matches)

    result = model.predict("Güçlü FK", "Zayıf SK")
    print("Güçlü FK (ev) vs Zayıf SK (deplasman):")
    for k, v in result.items():
        print(f"  {k}: {v}")

    total_prob = result["home_win_probability"] + result["draw_probability"] + result["away_win_probability"]
    assert abs(total_prob - 1.0) < 1e-6, "Olasılıklar 1'e toplanmıyor!"
    assert result["home_win_probability"] > result["away_win_probability"], (
        "Güçlü takımın kazanma olasılığı zayıf takımdan yüksek çıkmalıydı!"
    )

    print("\nSelf-test BAŞARILI: olasılıklar 1'e toplanıyor ve güçlü takım daha yüksek galibiyet "
          "olasılığına sahip çıktı.")


if __name__ == "__main__":
    _self_test()
