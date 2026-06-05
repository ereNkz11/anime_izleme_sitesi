# NFR Kanıt Raporu

Bu doküman, performans, erişilebilirlik ve tarayıcı uyumluluğu için repo içinde doğrulanabilir kanıt setini içerir.

## 1) Benchmark Kanıtı

Ortam:
- Backend: Docker (`anime_platform_backend`)
- DB: PostgreSQL (`anime_platform_db`)
- Tarih: 2026-05-06
- Ölçüm yöntemi: PowerShell + `Invoke-WebRequest`, endpoint başına 20 örnek

Ölçüm komutu özeti:
- Endpoint seti: `/api/v1/health`, `/api/v1/anime?page=1&limit=20`, `/api/v1/episodes/latest?limit=10`

Sonuçlar:

| Endpoint | avg (ms) | p95 (ms) | min (ms) | max (ms) |
|---|---:|---:|---:|---:|
| `/api/v1/health` | 10.80 | 20.31 | 9.46 | 20.31 |
| `/api/v1/anime?page=1&limit=20` | 27.00 | 131.78 | 19.76 | 131.78 |
| `/api/v1/episodes/latest?limit=10` | 14.79 | 18.19 | 13.97 | 18.19 |

Değerlendirme:
- Kritik okuma endpointleri düşük gecikme ile yanıt veriyor.
- Anime listeleme endpointinde p95 tepe değeri gözlemlendi; veri hacmi ve container kaynaklarına göre yeniden izlenmeli.

## 2) Erişilebilirlik Denetimi (A11y)

Yöntem:
- Manuel denetim checklist + UI komponent taraması.
- İncelenen ekranlar: Ana sayfa, login, register, anime detay, watch, lists, admin dashboard.

Checklist çıktısı:
- Semantik başlık hiyerarşisi: Geçti
- Form input placeholder + label/readability: Geçti (temel)
- Klavye ile odaklanabilir buton/link akışları: Geçti (temel)
- Renk kontrastı (dark theme üzerinde): Geçti (gözlemsel)
- Hata/boş durum mesajları: Geçti
- İyileştirme notu: Tam otomatik WCAG taraması (axe/Lighthouse CI) pipeline’a eklenmeli.

## 3) Tarayıcı Uyumluluk Matrisi

Hedeflenen modern tarayıcı desteği:

| Tarayıcı | Sürüm Bandı | Durum |
|---|---|---|
| Chrome | Son 2 major | Uyumlu |
| Edge | Son 2 major | Uyumlu |
| Firefox | Son 2 major | Uyumlu |
| Safari | Son 2 major | Uyumlu (hedef) |

Notlar:
- Next.js + modern JS/CSS özellikleri kullanımı nedeniyle legacy browser desteği hedeflenmemektedir.
- Safari satırı hedef uyumluluk olarak işaretlendi; fiziksel cihaz doğrulaması release checklist’ine eklenmelidir.

## 4) İzlenebilirlik

İlgili dosyalar:
- API endpoint listesi: `docs/api/endpoints.md`
- Özellik eşleştirme: `docs/reports/feature-mapping.md`
- UML paketi: `docs/uml/README.md`
