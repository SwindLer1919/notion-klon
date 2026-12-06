# Notion Klonu

Python dersi projesi. Backend `backend/` (FastAPI, SQLAlchemy, SQLite, JWT, pytest), frontend `frontend/` (React + Vite, BlockNote).

## Komutlar

- Backend testleri: `cd backend && uv run pytest`
- Backend sunucusu: `cd backend && uv run fastapi dev app/main.py`
- Frontend: `cd frontend && npm run dev` (lint: `npm run lint`, derleme: `npm run build`)

## Git kuralları

- Her özellik tamamlanıp testler geçtiğinde değişiklikleri commit'le ve GitHub'a push et.
- Commit mesajları Türkçe ve açıklayıcı olsun (ör. "Sayfa silme ve çöp kutusu eklendi").
- Testler geçmiyorsa push atma, önce hatayı düzelt.
- .env, veritabanı dosyası (*.db), node_modules ve pycache asla commit'lenmesin.

## Kod kuralları

- Kütüphane kodu yazmadan önce Context7 ile güncel dokümantasyona bak.
- @blocknote/xl-* paketlerini kullanma (GPL lisanslı, projemiz MIT).
- Kodda Türkçe açıklama yorumları kullan.

## İlerleme

Her adım bittiğinde bu listeyi güncelle: adımı [x] yap, oluşan dosyaları, çalışan özellikleri ve test sayısını yaz.

- [x] **1. Proje iskeleti**
  - Dosyalar: `README.md`, `.gitignore`, `backend/pyproject.toml`, `backend/.env.example`, `backend/app/config.py`, `backend/app/main.py`, `backend/app/api/routes/health.py`, `backend/tests/conftest.py`, `backend/tests/test_health.py`, `frontend/` (Vite + React: `vite.config.js`, `index.html`, `src/main.jsx`, `src/App.jsx`, `src/index.css`)
  - Çalışan: `GET /api/health`; Vite `/api` isteklerini `localhost:8000`'e yönlendiriyor; frontend backend durumunu gösteriyor
- [x] **2. Veritabanı ve modeller**
  - Dosyalar: `backend/app/database.py`, `backend/app/models/user.py`, `backend/app/models/page.py`, `backend/tests/test_models.py`
  - Çalışan: SQLite bağlantısı, açılışta tablo oluşturma, yabancı anahtar denetimi, UTC tarih tipi; `User` (e-posta küçük harfe çevrilir) ve `Page` (iç içe sayfa, sıralama, favori, çöp alanları, içerik JSON olarak); testler için bellek içi veritabanı
- [x] **3. Kimlik doğrulama**
  - Dosyalar: `backend/app/core/security.py`, `backend/app/api/deps.py`, `backend/app/api/routes/auth.py`, `backend/app/schemas/user.py`, `backend/app/schemas/auth.py`, `backend/tests/test_auth.py`
  - Çalışan: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`; Argon2 şifre özeti, JWT (HS256, 24 saat); `get_current_user` bağımlılığı; `auth_headers` test fixture'ı
- Testler: **34** (health 1, modeller 12, auth 21), hepsi geçiyor
- [ ] 4. Sayfa API'si: oluşturma, listeleme, güncelleme, silme ve sayfa ağacı
- [ ] 5. Blok API'si: blokları kaydetme, güncelleme, sıralama
- [ ] 6. Frontend iskeleti: React + Vite, giriş ekranı
- [ ] 7. Sol menüde sayfa ağacı ve BlockNote editörünün backend'e bağlanması
- [ ] 8. Arama
- [ ] 9. Favoriler
- [ ] 10. Çöp kutusu (yumuşak silme) ve geri yükleme
- [ ] 11. Arayüzün Notion'a benzetilmesi (frontend-design skill'i ile)
- [ ] 12. README: kurulum, çalıştırma ve ekran görüntüleri
