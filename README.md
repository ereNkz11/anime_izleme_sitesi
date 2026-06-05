# Anime İzleme Platformu

> 🚀 **HIZLI BAŞLANGIÇ:** Lütfen projezipini açtıktan sonra [`QUICKSTART.md`](QUICKSTART.md) dosyasını oku!

## Proje açıklaması

JWT tabanlı kimlik doğrulama, rol bazlı yetkilendirme ve premium abonelik kurgusu içeren; FastAPI + Next.js mimarisi ile geliştirilen web tabanlı anime izleme platformudur.

## Projenin amacı

- Anime içeriklerini modern bir arayüz üzerinden listelemek, izletmek ve kullanıcı etkileşimlerini yönetmek
- Üyelik, rol yönetimi ve premium erişim kontrolünü uçtan uca göstermek
- Yazılım mühendisliği sürecinde dokümantasyon, sürümleme ve proje düzeni standartlarını uygulamak

## Kullanılan teknolojiler

- Frontend: Next.js (App Router), React, TypeScript, TailwindCSS
- Backend: FastAPI, Pydantic, SQLAlchemy
- Veritabanı: PostgreSQL
- Migration: Alembic
- Auth: JWT (`python-jose`), `passlib`
- Container: Docker, Docker Compose

## Kurulum

### Yerel backend

```bash
cd backend
pip install -r requirements/base.txt
alembic upgrade head
python app/db/seed_data.py
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Yerel frontend

```bash
cd frontend
npm install
npm run dev
```

`frontend/.env.local` içinde en az şu değişken olmalıdır:

```env
NEXT_PUBLIC_API_BASE_URL=/api/v1
```

`backend` için opsiyonel seed değişkenleri:

```env
SEED_USE_JIKAN=1
SEED_JIKAN_LIMIT=12
```

## Docker ile çalıştırma

```bash
docker-compose up --build
```

Migration ve seed:

Not: Backend container başlangıcında migration ve seed işlemleri otomatik çalışır.
İstenirse elle de çalıştırılabilir:
```bash
docker-compose exec backend alembic upgrade head
docker-compose exec backend python app/db/seed_data.py
```

## Backend endpointleri

Detaylı endpoint listesi: [docs/api/endpoints.md](docs/api/endpoints.md)

Notlar:
- Tür yönetimi endpointleri: `POST/PUT/DELETE /api/v1/genres/*` (admin, content_manager)
- Premium bölüm stream erişimi: `GET /api/v1/episodes/{id}/stream` için premium bölümde giriş + aktif abonelik zorunludur.

## Frontend sayfaları

- Kullanıcı: `/`, `/anime`, `/anime/[slug]`, `/watch/[episodeId]`, `/login`, `/register`, `/profile`, `/favorites`, `/lists`, `/history`, `/subscription`, `/search`
- Admin: `/admin`, `/admin/users`, `/admin/anime`, `/admin/seasons`, `/admin/episodes`, `/admin/comments`, `/admin/subscriptions`

## Roller

- `member`: standart kullanıcı
- `content_manager`: anime/sezon/bölüm içerik yönetimi
- `admin`: tam yönetim (kullanıcı, moderasyon, dashboard, abonelik görüntüleme)

## Test kullanıcıları

Seed script ile örnek kullanıcılar oluşturulur:

- Admin: `admin@animeplatform.local`
- Content Manager: `editor@animeplatform.local`
- Member: `member@animeplatform.local`

Not: Şifreler seed script içindeki değerlerle üretilir; gerekirse `backend/app/db/seed_data.py` içinden güncellenebilir.

## Proje klasör yapısı

```text
backend/
	app/
		api/
		core/
		db/
		models/
		repositories/
		schemas/
		services/
	alembic/
frontend/
	src/
		app/
		components/
		services/
		styles/
		types/
docker/
docs/
	api/
	db/
	reports/
	screenshots/
```

## Ekran görüntüleri

Ekran görüntüleri `screenshots/` klasörü altında saklanmalıdır. Teslim öncesi aşağıdaki sayfalardan güncel görseller eklenmesi önerilir:

- Ana sayfa
- Anime detay sayfası
- İzleme sayfası
- Admin paneli

## Özellikler

- JWT ile kimlik doğrulama ve rol bazlı yetkilendirme
- Premium içerik erişim kontrolü (abonelik doğrulama)
- Anime, sezon, bölüm yönetimi (admin/content_manager)
- Favoriler, listeler, izleme geçmişi, yorum ve puanlama
- 10 yıldızlı etkileşimli puanlama arayüzü
- Açık/Koyu tema desteği

## Geliştirme önerileri

- Otomatik test kapsamının artırılması (unit + integration)
- CI pipeline (lint, test, build) eklenmesi
- Görsel varlık yönetimi ve placeholder dosyalarının tamamlanması
- API rate limiting ve güvenlik sertleştirmeleri

## Katkıda bulunan kişi(ler)

- Eren Kuzu
- Nariman Hüseynov
- Yunus Emre Keyif
- Eren Yıldız
- Fahri Temel