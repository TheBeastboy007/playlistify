# Playlistify — Universal Playlist Hub

Transfer, sync, export, and manage playlists across Spotify, YouTube Music, and more.

## Stack

- **Frontend:** React 19, Vite, Tailwind CSS 4, Neo Brutalism UI
- **Backend:** FastAPI, PostgreSQL, Celery + Redis
- **Platforms:** Spotify & YouTube Music (more coming soon)

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
cp .env.example .env     # fill in values
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Run the Celery worker (separate terminal):

```bash
celery -A app.workers.celery_app worker --loglevel=info
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173

## OAuth Setup

1. **Spotify:** Create an app at https://developer.spotify.com — set redirect URI to `http://localhost:8000/api/v1/auth/spotify/callback`
2. **Google/YouTube:** Create credentials at https://console.cloud.google.com — redirect URI `http://localhost:8000/api/v1/auth/google/callback`, enable YouTube Data API v3

## API Docs

http://localhost:8000/api/docs
