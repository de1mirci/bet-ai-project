"""
Backend'de hiç takım/maç verisi yokken pipeline'ı uçtan uca test edebilmek
için sentetik bir mini lig oluşturur: 6 kurgusal takım, gidiş-dönüş round-robin
maçlar, skorlar bilinen "gerçek güç" değerlerine göre Poisson dağılımından
örneklenir.

ÖNEMLİ: Bu veriler GERÇEK MAÇ SONUÇLARI DEĞİLDİR — sadece API + model
pipeline'ını test etmek için üretilmiş rastgele/sentetik veridir. Gerçek
geçmiş maç verisini ayrı bir veri kaynağından (resmi lig API'si, CSV içe
aktarma vb.) çekip yüklemen gerekecek; bu script onun yerini tutmaz.

Kullanım:
    python seed_sample_data.py
"""

import math
import os
import random
from datetime import datetime, timedelta

import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000/api")

SYNTHETIC_TEAMS = [
    {"name": "Sahil FK", "true_attack": 1.6, "true_defense": 0.8},
    {"name": "Orman SK", "true_attack": 1.3, "true_defense": 0.9},
    {"name": "Kale Spor", "true_attack": 1.0, "true_defense": 1.0},
    {"name": "Yıldız BK", "true_attack": 0.9, "true_defense": 1.1},
    {"name": "Liman GK", "true_attack": 0.8, "true_defense": 1.2},
    {"name": "Tepe AK", "true_attack": 0.7, "true_defense": 1.3},
]

HOME_ADVANTAGE = 1.15


def poisson_sample(lam: float) -> int:
    """Knuth'un basit Poisson örnekleme algoritması (numpy/scipy bağımlılığı olmadan)."""
    l_threshold = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        k += 1
        p *= random.random()
        if p <= l_threshold:
            return k - 1


def create_teams() -> dict:
    name_to_id = {}
    for team in SYNTHETIC_TEAMS:
        resp = requests.post(
            f"{API_BASE_URL}/teams/", json={"name": team["name"], "league": "Test Ligi"}
        )
        resp.raise_for_status()
        team_id = resp.json()["id"]
        name_to_id[team["name"]] = team_id
        print(f"Takım oluşturuldu: {team['name']} (id={team_id})")
    return name_to_id


def create_finished_matches(name_to_id: dict) -> int:
    start_date = datetime(2025, 8, 1, 19, 0)
    match_count = 0

    for home in SYNTHETIC_TEAMS:
        for away in SYNTHETIC_TEAMS:
            if home["name"] == away["name"]:
                continue

            lambda_home = 1.2 * home["true_attack"] * away["true_defense"] * HOME_ADVANTAGE
            lambda_away = 1.0 * away["true_attack"] * home["true_defense"]

            home_score = poisson_sample(lambda_home)
            away_score = poisson_sample(lambda_away)
            match_date = start_date + timedelta(days=match_count * 3)

            create_resp = requests.post(
                f"{API_BASE_URL}/matches/",
                json={
                    "home_team_id": name_to_id[home["name"]],
                    "away_team_id": name_to_id[away["name"]],
                    "league": "Test Ligi",
                    "season": "2025-2026",
                    "match_date": match_date.isoformat(),
                    "status": "finished",
                },
            )
            create_resp.raise_for_status()
            match_id = create_resp.json()["id"]

            # POST /matches/ skor almıyor (henüz oynanmamış maçlar için tasarlandı),
            # o yüzden skoru ayrıca PUT ile yazıyoruz.
            requests.put(
                f"{API_BASE_URL}/matches/{match_id}",
                json={"home_score": home_score, "away_score": away_score},
            ).raise_for_status()

            match_count += 1

    return match_count


if __name__ == "__main__":
    print("UYARI: Bu script SENTETİK (gerçek olmayan) test verisi oluşturacak.")
    print(f"Hedef API: {API_BASE_URL}\n")

    team_ids = create_teams()
    total = create_finished_matches(team_ids)

    print(f"\nToplam {total} sentetik (tamamlanmış) maç oluşturuldu.")
    print("Şimdi status='scheduled' bir maç oluşturup, run_prediction.py --match-id <id> "
          "ile tahmin üretebilirsin.")
