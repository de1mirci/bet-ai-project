"""
Kullanım:
    python run_prediction.py --match-id 5
    python run_prediction.py --match-id 5 --dry-run   (hesaplar ama backend'e yazmaz)

Adımlar:
1. Backend API'den tamamlanmış (status=finished) tüm maçları çeker.
2. PoissonGoalModel'i bu verilerle eğitir.
3. Verilen match_id'deki maç için (genelde status='scheduled' olan, henüz
   oynanmamış bir maç) tahmin üretir.
4. Tahmini POST /api/predictions/ ile backend'e yazar.

Not: ai-core, backend'in veritabanına DOĞRUDAN bağlanmıyor — her şey HTTP API
üzerinden yürüyor. Bu, model katmanını backend'den bağımsız geliştirip
dağıtabilmeni sağlıyor (ileride ayrı bir worker/cron job olarak çalıştırmak
istediğinde mimari değişikliği gerekmez).
"""

import argparse
import os

import requests
from dotenv import load_dotenv

from poisson_model import PoissonGoalModel

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000/api")
MODEL_NAME = "poisson_baseline"
MODEL_VERSION = "v1"


def fetch_finished_matches() -> list[dict]:
    resp = requests.get(f"{API_BASE_URL}/matches/", params={"status": "finished"})
    resp.raise_for_status()
    matches = resp.json()
    return [m for m in matches if m["home_score"] is not None and m["away_score"] is not None]


def fetch_match(match_id: int) -> dict:
    resp = requests.get(f"{API_BASE_URL}/matches/{match_id}")
    resp.raise_for_status()
    return resp.json()


def post_prediction(match_id: int, prediction: dict) -> dict:
    payload = {
        "match_id": match_id,
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "home_win_probability": prediction["home_win_probability"],
        "draw_probability": prediction["draw_probability"],
        "away_win_probability": prediction["away_win_probability"],
        "predicted_home_score": prediction["expected_home_goals"],
        "predicted_away_score": prediction["expected_away_goals"],
        "confidence_score": prediction["confidence_score"],
    }
    resp = requests.post(f"{API_BASE_URL}/predictions/", json=payload)
    resp.raise_for_status()
    return resp.json()


def main():
    parser = argparse.ArgumentParser(description="Poisson baseline ile maç tahmini üret")
    parser.add_argument("--match-id", type=int, required=True, help="Tahmin üretilecek maçın ID'si")
    parser.add_argument("--dry-run", action="store_true", help="Tahmini hesapla ama backend'e yazma")
    args = parser.parse_args()

    print("Tamamlanmış maçlar çekiliyor...")
    finished = fetch_finished_matches()
    print(f"{len(finished)} tamamlanmış maç bulundu.")
    if len(finished) < 10:
        print("UYARI: Güvenilir bir model için idealde bir sezonun tamamına yakın veri "
              "(örn. 100+ tamamlanmış maç) gerekir. Az veriyle tahminler çok oynak olabilir.")

    model = PoissonGoalModel()
    model.fit(finished)

    match = fetch_match(args.match_id)
    print(f"\nTahmin ediliyor: {match['home_team']} vs {match['away_team']} "
          f"({match.get('league', '-')})")

    prediction = model.predict(match["home_team"], match["away_team"])
    print("\nSonuç:")
    for k, v in prediction.items():
        print(f"  {k}: {v}")

    if args.dry_run:
        print("\n--dry-run aktif: backend'e yazılmadı.")
        return

    saved = post_prediction(args.match_id, prediction)
    print(f"\nKaydedildi -> prediction id: {saved['id']}")


if __name__ == "__main__":
    main()
