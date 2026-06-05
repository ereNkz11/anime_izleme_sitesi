# 🚀 HIZLI BAŞLANGIÇ KILAVUZU

Proje zip dosyasını açtıktan sonra siteyi çalıştırmak için bu adımları takip edin.

## ✅ Ön Gereksinimler

Aşağıdaki yazılımlar bilgisayarınızda kurulu olmalıdır:

1. **Docker Desktop** - [İndir](https://www.docker.com/products/docker-desktop)
   - Windows 10/11 Pro, Enterprise veya Home + WSL 2
   - RAM: En az 4GB (8GB+ önerilen)

2. **VS Code** (Opsiyonel ama önerilen) - [İndir](https://code.visualstudio.com/)

3. **PowerShell** veya **Command Prompt** (Windows'da var zaten)

---

## 📦 Proje Kurulumu

### Adım 1: Zip dosyasını çıkart

```
anime-izleme-platformu/ klasörü masaüstüne veya istediğin yere koy
```

### Adım 2: Terminali aç

VS Code'u aç → Terminal → New Terminal (Ctrl + `)

**VEYA** projede sağ tıkla → "Open in Terminal"

### Adım 3: Docker Desktop'ı başlat

- Başlat menüsünden "Docker Desktop" ara ve aç
- Tray'de Docker simgesi görene kadar bekle (30-60 saniye)

---

## 🎯 SİTEYİ ÇALIŞTIR

Terminalde bu komutu çalıştır:

```bash
docker compose up --build
```

### Ne olacak?

```
1. Docker images build edilecek (ilk kez 3-5 dakika sürebilir)
2. PostgreSQL veritabanı başlayacak
3. Backend servisi 8000 portunda açılacak ✓
4. Frontend servisi 3000 portunda açılacak ✓
5. Örnek anime verileri yüklenecek (18 anime)
```

### Başarılı mı?

Son satırda şunu görürsen:

```
anime_platform_frontend  | ✓ Ready in 3.2s
anime_platform_backend   | Application startup complete.
```

🎉 **HAZIRSIN!**

---

## 🌐 Siteyi Aç

Tarayıcında bu adresleri aç:

### Frontend (Kullanıcı Arayüzü)
```
http://localhost:3000
```

### Backend API (Teknik)
```
http://localhost:8000/docs
```

---

## 👤 Test Hesapları

Siteye giriş yap (Test Et menüsü):

```
Email: admin@animeplatform.local
Şifre: admin123

VEYA

Email: member@animeplatform.local
Şifre: member123

VEYA

Email: editor@animeplatform.local
Şifre: editor123
```

---

## ⚠️ Sorun Giderme

### Problem: "Docker daemon is not running"

**Çözüm:**
- Başlat menüsünden Docker Desktop'ı aç
- 1 dakika bekle, tekrar `docker compose up --build` çalıştır

### Problem: "Port 3000 already in use"

**Çözüm:**
```bash
# Terminalde:
docker compose down

# Tekrar başlat:
docker compose up --build
```

### Problem: "Veritabanı bağlantı hatası"

**Çözüm:**
```bash
# Terminalde (Ctrl + C ile durdu sonra):
docker compose down --volumes
docker compose up --build
```

### Problem: "npm install error"

**Çözüm:**
```bash
# Her şeyi sıfırla:
docker compose down --volumes
docker system prune -a
docker compose up --build
```

---

## 🛑 Siteyi Durdur

Terminal'de **Ctrl + C** tuşlarına basıp bekle.

Arka planda çalışmaya devam ederse:

```bash
docker compose down
```

---

## 📁 Proje Yapısı

```
anime-izleme-platformu/
├── backend/          # FastAPI sunucusu (port 8000)
├── frontend/         # Next.js arayüzü (port 3000)
├── docker/           # Docker ayar dosyaları
├── docs/             # Dokümantasyon
└── docker-compose.yml # Tüm servisleri başlatan dosya
```

---

## 🔄 Kod Değiştir & Yenile

**Backend değiştirsen:** Otomatik yenilenir (hot reload)
**Frontend değiştirsen:** Sayfa otomatik yenilenir

---

## 💡 İpuçları

- Terminalde `docker compose logs` ile hataları görebilirsin
- Tarayıcı konsolunda (F12) frontend hataları görünür
- `http://localhost:8000/docs` → API test interfacesi

---

## ✨ Başarılar!

Sorumu varsa Git issues açabilir veya arkadaşlarını etiketleyebilirsin.

Happy coding! 🎬🚀
