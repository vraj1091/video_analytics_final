# EyeSpot VideoAnalytics — Project Overview

## What This Is
A full-stack SaaS AI video analytics platform for retail security monitoring.
- **Backend**: FastAPI + SQLite + Python 3.11
- **Frontend**: React + TypeScript + Vite + TailwindCSS
- **AI Models**: YOLOv8, MediaPipe, ByteTrack

## Directory Structure
```
video_analytics/
├── backend/                    ← FastAPI backend (port 8000)
│   ├── app/
│   │   ├── main.py             ← App entry, lifespan, alert callbacks
│   │   ├── database.py         ← SQLite WAL mode, startup data fix
│   │   ├── config.py           ← Settings (DEBUG=false, ports, models)
│   │   ├── models/             ← SQLAlchemy ORM models
│   │   ├── routes/             ← FastAPI routers
│   │   ├── services/           ← All AI/detection services
│   │   ├── schemas/            ← Pydantic schemas
│   │   └── utils/              ← Auth, timezone, detection_utils
│   ├── security_system.db      ← SQLite database
│   ├── alert_images/           ← Captured alert JPEGs
│   ├── pending_reviews/        ← Shoplifting review frames (persisted)
│   ├── training_data/          ← Auto-trainer YOLO dataset
│   └── run.py                  ← Start: python run.py
├── frontend/                   ← Vite React app (port 5173)
│   ├── src/
│   │   ├── pages/              ← All page components
│   │   ├── components/         ← Shared components
│   │   ├── api/index.ts        ← All API calls
│   │   └── types/index.ts      ← TypeScript types
│   └── dist/                   ← Production build
└── detect/                     ← YOLO model weights
    ├── shoplifting_focused/weights/best.pt  ← PRIMARY shoplifting model
    └── v1i_shoplifting/weights/best.pt      ← Fallback model
```

## How to Run
```bash
# Backend (terminal 1)
cd video_analytics/backend
python run.py          # starts on port 8000

# Frontend dev (terminal 2)  
cd video_analytics/frontend
npm run dev            # starts on port 5173

# Frontend production build
npm run build
```

## Key Facts
- Backend port: **8000** (API only)
- Frontend port: **5173** (dev) or served from dist/
- Database: `video_analytics/backend/security_system.db`
- All cameras have `company_id=NULL` (visible to all users)
- All users are set to `is_superadmin=1` on startup (via database.py startup fix)
- `redirect_slashes=False` on FastAPI app (prevents 307 auth token loss)
