# Özellik Eşleştirme Tablosu

| Gereksinim | Backend Karşılığı | Frontend Karşılığı | Durum |
|---|---|---|---|
| Kayıt / giriş / JWT | `/auth/register`, `/auth/login`, `/auth/me` | `/login`, `/register`, navbar auth | Tamamlandı |
| Kullanıcı profil modülü | `/users/me`, `/users/me/avatar` | `/profile` | Tamamlandı |
| Anime listeleme ve detay | `/anime`, `/anime/{slug}` | `/anime`, `/anime/[slug]` | Tamamlandı |
| Tür filtreleme / arama | `/anime?search&genre_id`, `/genres` | `/anime`, `/search` | Tamamlandı |
| Tür yönetimi | `/genres` (POST/PUT/DELETE) | `/admin/anime` | Tamamlandı |
| Sezon ve bölüm görüntüleme | `/anime/{id}/seasons`, `/seasons/{id}/episodes`, `/episodes/{id}`, `/episodes/latest` | `/anime/[slug]`, `/watch/[episodeId]`, ana sayfa duyurular | Tamamlandı |
| Harici video stream uyumluluğu | `/episodes/{id}/stream` (premium içerikte giriş + aktif abonelik zorunlu) | `/watch/[episodeId]` | Tamamlandı |
| Favoriler | `/favorites/*` | `/favorites`, anime detay favori aksiyonu | Tamamlandı |
| Özel liste yönetimi (watchlist/custom) | `/lists/*` | `/lists`, navbar Listelerim | Tamamlandı |
| Yorum ve moderasyon | `/reviews/*`, `/admin/comments*` | anime detay yorum formu, `/admin/comments` | Tamamlandı |
| Puanlama | `/ratings/*` | anime detay puan formu | Tamamlandı |
| İzleme geçmişi | `/history/*` | `/history`, `/watch/[episodeId]` | Tamamlandı |
| Abonelik | `/subscriptions/me`, `/subscriptions/mock-buy` | `/subscription` | Tamamlandı |
| Admin dashboard + ileri analitik | `/admin/dashboard` (zaman serisi + aktiflik + watch minutes + top reviewed) | `/admin` | Tamamlandı |
| Kullanıcı yönetimi | `/admin/users*` | `/admin/users` | Tamamlandı |
| Anime yönetimi | `/anime` (POST/PUT/DELETE) | `/admin/anime` | Tamamlandı |
| Sezon yönetimi | `/seasons` (POST) | `/admin/seasons` | Tamamlandı |
| Bölüm yönetimi | `/episodes` (POST) | `/admin/episodes` | Tamamlandı |
| Abonelik görüntüleme (admin) | `/admin/subscriptions` | `/admin/subscriptions` | Tamamlandı |
