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
