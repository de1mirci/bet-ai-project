# AI / Analiz Çekirdeği

Şu an burada bir **Poisson baseline modeli** var (`poisson_model.py`) — takımların
ev/deplasman hücum-savunma güçlerini lig ortalamasına göre çıkarıp, iki takım
arasındaki beklenen gol sayısından 1/X/2 olasılıklarını ve en olası skoru hesaplıyor.
Bağımsız bir self-test ile (`python poisson_model.py`) doğrulandı, ayrıca backend'e
karşı gerçek bir uçtan-uca testten geçti (sentetik veri → model → tahmin → DB'ye yazma).

ai-core, backend'in veritabanına **doğrudan bağlanmıyor** — her şey HTTP API
üzerinden yürüyor. Bu, model katmanını backend'den bağımsız geliştirip
dağıtabilmeni sağlıyor; üretimde ayrı bir cron job/worker olarak çalıştırmak
istediğinde mimari değişikliği gerekmez.

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `poisson_model.py` | Modelin kendisi (`fit()` + `predict()`). Bağımsız çalıştırılabilir: `python poisson_model.py` sentetik veriyle self-test yapar, API'ye ihtiyaç duymaz. |
| `run_prediction.py` | Backend'den tamamlanmış maçları çeker, modeli eğitir, verilen `--match-id` için tahmin üretip `POST /api/predictions/` ile yazar. |
| `seed_sample_data.py` | Backend boşken pipeline'ı test edebilmek için **sentetik** (gerçek olmayan) 6 takımlık mini lig + 30 maçlık veri oluşturur. |

## Kurulum ve Kullanım

```bash
cd ai-core
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # API_BASE_URL gerekirse değiştir
```

Backend ayaktayken (gerçek Postgres'in bağlı, `flask run` çalışıyor):

```bash
# 1) Elinde gerçek geçmiş maç verisi yoksa, pipeline'ı test etmek için sentetik veri yükle
python seed_sample_data.py

# 2) Henüz oynanmamış (status='scheduled') bir maç oluştur (API üzerinden veya frontend'den)

# 3) O maç için tahmin üret ve backend'e yaz
python run_prediction.py --match-id <id>

# Sadece hesaplayıp DB'ye yazmadan görmek istersen:
python run_prediction.py --match-id <id> --dry-run
```

## Gerçek veriyle nasıl ilerlenir?

`seed_sample_data.py` tamamen sentetik veri üretir — gerçek tahminler için
gerçek geçmiş maç sonuçlarını (resmi lig API'si, CSV içe aktarma, web scraping
vb.) `teams`/`matches` tablolarına yüklemen gerekiyor. Model, `status='finished'`
olan ve skoru dolu olan her maçı otomatik olarak eğitim verisi olarak kullanıyor
— veri kaynağı ne olursa olsun aynı `fit()` mantığı çalışır.

## Sırada ne var?

- Daha fazla geçmiş veri (idealde 100+ maç/lig) yüklendikçe model otomatik iyileşir
- `confidence_score` şu an basitçe `max(home_win, draw, away_win)` — istersen entropi
  tabanlı bir güven skoruna geçebiliriz
- İleride XGBoost/scikit-learn ile daha güçlü bir model denenebilir; bu Poisson
  modeli onun karşılaştırılacağı **baseline** olarak kalır (yeni model gerçekten
  daha iyi mi, yoksa sadece daha karmaşık mı — bunu ölçmek için referans noktası)
