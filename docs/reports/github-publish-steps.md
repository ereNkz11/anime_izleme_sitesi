# GitHub Yayınlama Adımları (Hazır Komut Akışı)

Bu adımları proje kök dizininde çalıştırın.

## 1) Git durumunu kontrol et

```bash
git status
```

## 2) Gerekirse repository başlat

```bash
git init
```

## 3) Uzak repo ekle (kendi URL’in ile değiştir)

```bash
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/<kullanici-adi>/<repo-adi>.git
```

## 4) Ana branch ayarı

```bash
git branch -M main
```

## 5) Dosyaları stage et

```bash
git add .
```

## 6) İlk commit

```bash
git commit -m "feat: proje3 teslim sürümü (docs, ui, bugfix)"
```

## 7) GitHub’a push

```bash
git push -u origin main
```

## 8) Son kontrol listesi

- README başlıkları tamam mı?
- `screenshots/` klasöründe görseller var mı?
- `docs/reports/project3-improvements-report.md` mevcut mu?
- `.gitignore` gereksiz dosyaları dışlıyor mu?
- Proje root’ta `docker-compose.yml`, `backend/`, `frontend/`, `docs/` var mı?

## 9) Örnek anlamlı commit geçmişi (opsiyonel)

```bash
git add frontend/src/app/watch/[episodeId]/page.tsx
git commit -m "fix: youtube izleme süresi takibini iyileştir"

git add frontend/src/components/layout/navbar.tsx frontend/src/styles/globals.css
git commit -m "feat: açık/koyu tema ve light mod okunabilirlik"

git add frontend/src/app/anime/[slug]/page.tsx
git commit -m "feat: 10 yildizli interaktif puanlama"

git add README.md docs/reports/*.md screenshots/.gitkeep
git commit -m "docs: proje3 README ve iyilestirme raporu"
```

## Not

- Burada `push` işlemi için GitHub hesabınızda yetki ve giriş (token/credential manager) gereklidir.
- Eğer uzaktan repo private ise davet/izin verilmiş olmalıdır.
