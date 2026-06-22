# Frontend (Next.js)

Backend'deki Maçlar/Takımlar/Tahminler verisini gösteren skor tabelası tarzı pano.

## Yapı

```
frontend/
├── app/
│   ├── layout.tsx       # Fontlar (Teko/Inter/IBM Plex Mono), NavBar
│   ├── globals.css      # Tasarım token'ları (renkler, focus stili, reduced-motion)
│   ├── page.tsx          # Özet panosu: takım/maç/tahmin sayıları + yaklaşan maçlar
│   ├── matches/page.tsx   # Durum filtreli maç listesi
│   └── predictions/page.tsx # Tahmin listesi (olasılık çubuklu)
├── components/
│   ├── ProbabilityBar.tsx  # İmza öğesi: 1-X-2 olasılık çubuğu
│   ├── MatchCard.tsx
│   ├── PredictionCard.tsx
│   ├── StatusPill.tsx
│   ├── StateMessage.tsx    # Boş/hata durumları için
│   └── NavBar.tsx
└── lib/
    ├── api.ts             # Backend'e tip-güvenli fetch katmanı
    └── format.ts           # Tarih formatlama (tr-TR)
```

## Kurulum

```bash
npm install
cp .env.local.example .env.local
# NEXT_PUBLIC_API_URL backend'in adresine işaret etmeli (varsayılan: http://localhost:5000/api)
npm run dev
```

Backend'in (bkz. `../backend/README.md`) ayrı bir terminalde çalışıyor olması gerekiyor —
bu uygulama veriyi tamamen `NEXT_PUBLIC_API_URL` üzerinden çekiyor, kendi veritabanı yok.

## Notlar

- Tüm sayfalar Server Component; veri her istekte backend'den taze çekiliyor (`cache: "no-store"`).
- `/matches` sayfası `?status=` query param'ı ile filtreleniyor (örn. `/matches?status=finished`).
- Tahminler sayfası, `Prediction.match_id` ile `Match` listesini istemci tarafında (lib/api.ts
  içinde, sayfa render edilmeden önce) birleştiriyor — backend'e dokunmamıza gerek kalmadı.
- Prod'a çıkmadan önce backend'deki CORS ayarını (`origins: "*"`) bu frontend'in domain'ine
  kısıtlamak gerekecek.
