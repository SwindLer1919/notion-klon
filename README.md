# Notion Klonu

Python dersi projesi: FastAPI backend + React (Vite) frontend ile basit bir Notion klonu.

| Katman   | Teknolojiler                                              |
|----------|-----------------------------------------------------------|
| Backend  | FastAPI, SQLAlchemy 2, SQLite, JWT, pytest                |
| Frontend | React, Vite, React Router, BlockNote                      |

## Gereksinimler

- Python 3.12+ ve [uv](https://docs.astral.sh/uv/)
- Node.js 20.19+ ve npm

## Kurulum ve çalıştırma

İki ayrı terminal açın.

### Backend (http://localhost:8000)

```bash
cd backend
cp .env.example .env        # SECRET_KEY değerini değiştirin
uv sync                     # sanal ortamı ve bağımlılıkları kurar
uv run fastapi dev app/main.py
```

API dokümantasyonu: http://localhost:8000/docs

### Frontend (http://localhost:5173)

```bash
cd frontend
npm install
npm run dev
```

Vite, `/api` ile başlayan istekleri backend'e yönlendirir; ayrıca CORS ayarı gerekmez.

## Testler

```bash
cd backend
uv run pytest
```

## Klasör yapısı

```
backend/   FastAPI uygulaması (app/) ve testleri (tests/)
frontend/  React + Vite uygulaması (src/)
```
