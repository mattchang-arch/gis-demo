# GIS Weather Demo

台灣即時氣象監測儀表板，整合中央氣象署 853 個自動氣象站資料，提供互動式地圖視覺化、空間範圍查詢與防災警報功能。

**Live Demo**: https://gis-weather-demo.pages.dev

## Features

- **互動式地圖** — Leaflet 地圖顯示全台氣象站，溫度色階標記（藍→紅）
- **空間範圍查詢** — 點擊地圖設定中心點 + 調整半徑，查詢範圍內測站（PostGIS `ST_DWithin`）
- **感測器詳情** — 點擊測站顯示溫度、濕度、風速、降雨量、海拔
- **防災警報** — 自動偵測高溫 ≥35°C / 強風 ≥10m/s / 大雨 ≥10mm/h，紅色閃爍標記 + 警報清單
- **深色模式** — 一鍵切換，地圖 tile 自動跟隨

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Vue 3 + TypeScript + Quasar Framework + Leaflet |
| Backend | Python FastAPI + SQLAlchemy + GeoAlchemy2 |
| Database | PostgreSQL + PostGIS (Supabase) |
| Data Source | 中央氣象署開放資料 API |
| Deployment | Cloudflare Pages (frontend) + Fly.io (backend) |

## API Endpoints

| Route | Method | Description |
|-------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/sensors` | GET | All sensors with latest observations |
| `/api/sensors/{id}` | GET | Sensor observation history |
| `/api/sensors/within` | POST | Spatial query: sensors within radius |
| `/api/sensors/bbox` | POST | Spatial query: sensors within bounding box |

## Local Development

### Prerequisites

- Python 3.12+
- PostgreSQL 15+ with PostGIS
- Node.js 18+ (or Bun)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user@localhost:5432/gis_demo"
export CWA_API_KEY="your-cwa-api-key"

# Create tables and seed data
python seed.py

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
bun install  # or npm install
bun run dev  # starts on http://localhost:9000
```

## Architecture

```
frontend/          Vue 3 + Quasar + Leaflet
  src/
    composables/   useSensors (API + alert logic)
    components/    MapView, SensorPopup, RangeFilter, AlertPanel
    pages/         IndexPage (main orchestrator)

backend/           FastAPI + PostGIS
  app/
    routers/       sensors (REST + spatial queries)
    models/        SQLAlchemy + GeoAlchemy2 models
    services/      CWA API fetcher
  seed.py          Data ingestion script
```
