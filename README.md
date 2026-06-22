# Futbol AI Tahmin Platformu

Maç verilerini işleyip istatistiksel/AI tabanlı tahminler üreten bir sistem.

## Klasör Yapısı

```
football-ai-platform/
├── backend/                 # Flask API + PostgreSQL şeması
│   ├── app/
│   │   ├── __init__.py      # App factory, blueprint kayıtları
│   │   ├── config.py        # .env'den Postgres bağlantı ayarları
│   │   ├── extensions.py    # db, migrate, cors nesneleri
│   │   ├── models/
│   │   │   ├── team.py        # Team modeli
│   │   │   ├── match.py       # Match modeli
│   │   │   └── prediction.py  # Prediction modeli
│   │   └── api/
│   │       ├── teams.py       # /api/teams/* endpoint'leri
│   │       ├── matches.py     # /api/matches/* endpoint'leri
│   │       └── predictions.py # /api/predictions/* endpoint'leri
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
├── frontend/                # Next.js skor tabelası panosu (/, /matches, /predictions)
└── ai-core/                  # Poisson baseline modeli (kuruldu, README'ye bak)
```

## Backend Kurulumu

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# .env içindeki DB_USER, DB_PASSWORD, DB_NAME değerlerini kendi Postgres'ine göre düzenle
```

### PostgreSQL veritabanını oluştur

```bash
# psql ile:
createdb football_ai_db

# veya psql içinden:
# CREATE DATABASE football_ai_db;
```

### Şemayı veritabanına uygula (Flask-Migrate / Alembic)

```bash
flask --app run.py db init
flask --app run.py db migrate -m "ilk şema: teams, matches, predictions"
flask --app run.py db upgrade
```

Bu adım `teams`, `matches`, `predictions` tablolarını gerçek Postgres'inde oluşturur.
Modellerde bir değişiklik yaptığında sadece `migrate` + `upgrade` adımlarını tekrar
çalıştırman yeterli; `init` bir kere yapılır.

### Sunucuyu çalıştır

```bash
flask --app run.py run --debug
# veya
python run.py
```

API artık `http://localhost:5000/api/...` adresinde ayakta.

## Mevcut Endpoint'ler

| Yöntem | Endpoint                          | Açıklama                          |
|--------|------------------------------------|------------------------------------|
| GET    | `/api/health`                      | Servis ayakta mı kontrolü          |
| GET    | `/api/teams/`                      | Tüm takımları listele              |
| POST   | `/api/teams/`                      | Yeni takım ekle                    |
| GET    | `/api/teams/<id>`                  | Tek takım getir                    |
| PUT    | `/api/teams/<id>`                  | Takım güncelle                     |
| DELETE | `/api/teams/<id>`                  | Takım sil                          |
| GET    | `/api/matches/?league=&status=&team_id=` | Maçları filtreli listele      |
| POST   | `/api/matches/`                    | Yeni maç ekle                      |
| GET    | `/api/matches/<id>`                | Tek maç getir                      |
| PUT    | `/api/matches/<id>`                | Maç güncelle (skor, durum vb.)     |
| DELETE | `/api/matches/<id>`                | Maç sil                            |
| GET    | `/api/predictions/?match_id=`      | Tahminleri listele                 |
| POST   | `/api/predictions/`                | Yeni tahmin kaydet (AI çekirdeği bunu çağıracak) |
| GET    | `/api/predictions/<id>`            | Tek tahmin getir                   |

## Frontend Kurulumu

```bash
cd frontend
npm install
cp .env.local.example .env.local
# NEXT_PUBLIC_API_URL backend'in adresine işaret etmeli (varsayılan: http://localhost:5000/api)
npm run dev
```

`http://localhost:3000` adresinde özet panosu (`/`), maç listesi (`/matches`, durum
filtreli) ve tahmin listesi (`/predictions`, olasılık çubuklu) açılır. Detaylar için
`frontend/README.md`. Üç parça da (backend + ai-core + frontend) gerçek veriyle
uçtan uca test edildi: sentetik bir mini lig backend'e yazıldı, Poisson modeli
bunun üzerinden eğitildi, üretilen tahmin backend'e kaydedildi, ve frontend'in
production build'i bu veriyi doğru şekilde render etti.

## Veri Modeli Mantığı

- **Team**: bir takımın temel bilgileri. `home_matches` / `away_matches` ilişkileriyle
  hem ev sahibi hem deplasman maçlarına erişilebiliyor.
- **Match**: `home_team_id` ve `away_team_id` ile iki takıma FK bağlı. `status` alanı
  (`scheduled/live/finished/postponed`) maçın durumunu takip eder; skorlar maç bitince
  doldurulur.
- **Prediction**: bir maça (`match_id`) bağlı, **birden fazla** model/versiyon aynı maç
  için farklı tahminler üretebilir (`model_name` ile ayırt edilir). Olasılıklar
  (`home_win_probability`, `draw_probability`, `away_win_probability`) ayrı sütunlar
  olarak tutulur — ileride doğruluk analizi (örn. Brier score, calibration) yaparken
  bu yapı doğrudan kullanılabilir.

Kod, gerçek bir Postgres'e bağlanmadan önce SQLite ile smoke-test edildi (model
ilişkileri, `to_dict()` çıktıları ve tüm endpoint'ler doğrulandı) — yani üzerine
inşa etmeye güvenle başlayabilirsin.

## Sırada Ne Var?

Üç ana parça da kuruldu ve uçtan uca doğrulandı: backend API + Postgres şeması,
Poisson baseline modeli (`ai-core/`), ve şimdi Next.js frontend (`frontend/` —
detaylar için `frontend/README.md`). Sırada önerim:
1. Gerçek geçmiş maç verisini (sentetik test verisi yerine) bir kaynaktan çekip yüklemek
2. Maç/tahmin detay sayfaları (`/matches/[id]`) eklemek
3. Trendyol mağaza verisiyle ilgisi olmayan bu projeyi ayrı bir repo/branch olarak organize etmek

## Canlıya Alma (Deployment) — Tamamen Ücretsiz, Kart Gerekmez

Üç ayrı ücretsiz servis kullanıyoruz: **Neon** (Postgres), **Render** (Flask backend),
**Vercel** (Next.js frontend). Sıra önemli — önce backend'in canlı adresini alıp
sonra frontend'e vermemiz gerekiyor.

### 0) Ön koşul: kod bir GitHub reposunda olmalı

Render ve Vercel ikisi de GitHub reponu bağlayarak deploy ediyor.

### 1) Neon — ücretsiz Postgres

1. neon.tech'te ücretsiz hesap aç (kart istemiyor)
2. Yeni proje oluştur, verilen **connection string**'i kopyala
   (`postgresql://...neon.tech/...?sslmode=require` formatında)

### 2) Render — Flask backend

1. render.com'da hesap aç (kart istemiyor) → **New > Web Service** → GitHub reponu bağla
2. **Root Directory**: `backend`
3. **Build Command**: `pip install -r requirements.txt`
4. **Start Command**: `gunicorn run:app --bind 0.0.0.0:$PORT`
5. Environment Variables ekle:
   - `DATABASE_URL` → Neon'dan kopyaladığın connection string
   - `SECRET_KEY` → rastgele bir string
   - `FLASK_ENV` → `production`
6. Deploy et, sana `https://senin-servis-adin.onrender.com` gibi bir adres verecek.
   Tablolar ilk açılışta otomatik oluşuyor (`db.create_all()` artık `create_app()`
   içinde) — manuel migration adımına gerek yok.

Not: Ücretsiz Render servisleri 15 dakika hareketsizlikten sonra uyur, ilk istek
30-60 saniye gecikebilir. Bu bir hata değil, ücretsiz katmanın doğal davranışı.

### 3) Vercel — Next.js frontend

1. vercel.com'da hesap aç (kart istemiyor) → **Add New Project** → GitHub reponu seç
2. **Root Directory**: `frontend`
3. Environment Variable ekle:
   - `NEXT_PUBLIC_API_URL` → `https://senin-servis-adin.onrender.com/api` (Render'dan aldığın adres + `/api`)
4. Deploy et — sana `https://senin-proje.vercel.app` gibi gerçek, paylaşılabilir bir adres verecek.

### 4) (Opsiyonel ama önerilir) CORS'u kısıtla

Backend şu an `origins: "*"` ile herkese açık (geliştirme ayarı). Vercel adresini
aldıktan sonra `backend/app/__init__.py` içindeki `cors.init_app(...)` satırını
`origins: ["https://senin-proje.vercel.app"]` yapıp Render'da yeniden deploy edebilirsin.
