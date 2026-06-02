# EyeSpot — Remaining Tasks
> Last updated: 2026-05-14
> Based on the Master Execution Plan from the multi-industry expansion session.

---

## ✅ COMPLETED

| # | What's Done | Where |
|---|-------------|-------|
| ✅ | `industry_mode` column added to Camera model | `backend/app/models/camera.py` |
| ✅ | `zone_type` column added to DetectionZone model | `backend/app/models/detection_zone.py` |
| ✅ | `ppe_detection_service.py` created | `backend/app/services/` |
| ✅ | `zone_intelligence_service.py` created | `backend/app/services/` |
| ✅ | `fall_detection_service.py` created | `backend/app/services/` |
| ✅ | `migrate_multi_industry.py` created & run | `backend/` |
| ✅ | All 16 DB columns exist (13 camera + 3 zone) | `security_system.db` |
| ✅ | Frontend `Camera` type has all industry fields | `frontend/src/types/index.ts` |
| ✅ | Frontend `DetectionZone` type has zone_type/area_m2/density_threshold | `frontend/src/types/index.ts` |
| ✅ | Frontend `DashboardStats` has multi-industry flags | `frontend/src/types/index.ts` |
| ✅ | Camera form includes Industry Mode dropdown + all toggles | `frontend/src/pages/Cameras.tsx` |
| ✅ | `IndustryFeatureToggles` component built | `frontend/src/components/IndustryFeatureToggles.tsx` |
| ✅ | Industry config + feature key mapping | `frontend/src/config/industry.ts` |
| ✅ | Camera API accepts all industry fields | `backend/app/routes/cameras.py` |
| ✅ | Dashboard API returns real DB counts for all detection types | `backend/app/routes/dashboard.py` |
| ✅ | Dashboard UI shows 10+ detection stat cards (multi-industry) | `frontend/src/pages/Dashboard.tsx` |
| ✅ | Backend intelligence upgrade (6 phases) | All service files |
| ✅ | Shoplifting detection v5 zero-false-positive hardening | `shoplifting_detection.py` |
| ✅ | Pose analyzer v5 hardening | `pose_analyzer.py` |
| ✅ | Behavior engine v5 hardening | `behavior_engine.py` |
| ✅ | Integrated detection fusion v5 hardening | `integrated_detection_service.py` |
| ✅ | Consensus engine, clip recorder, incident correlator | `backend/app/services/` |
| ✅ | Model health monitor, model router | `backend/app/services/` |
| ✅ | Retail intelligence service (full subject tracking) | `retail_intelligence_service.py` |
| ✅ | Portfolio site store with 8 industries | `portfolio_site/src/store/useStore.ts` |

---

## ❌ STILL REMAINING

---

### PHASE 2 — PPE Model Download

- [ ] Download a **PPE YOLOv8 model** from [Roboflow Universe](https://universe.roboflow.com/search?q=ppe%20detection%20yolov8)
  - Classes needed: `Hardhat`, `NO-Hardhat`, `Safety Vest`, `NO-Safety Vest`, `Person`
- [ ] Place it at: `backend/model/ppe_yolov8.pt`
- [ ] Verify it loads:
  ```powershell
  cd backend
  python -c "from ultralytics import YOLO; m = YOLO('model/ppe_yolov8.pt'); print(m.names)"
  ```
- [ ] Update `PPE_CLASSES` dict in `backend/app/services/ppe_detection_service.py` to match model class IDs.

---

### PHASE 8 — Portfolio Site Sync

File: `portfolio_site/src/store/useStore.ts`

- [ ] Update `industries` array statuses:
  - **Retail** → `live` ✅ (already done)
  - **Construction** → change to `live` once PPE model is downloaded and tested
  - **Warehousing** → change to `pilot` (zone intelligence is ready)
  - Others stay `coming-soon`

File: `portfolio_site/src/pages/Home.tsx`

- [ ] Replace hardcoded industry cards with **dynamic data from store** (`useStore().industries`)
- [ ] Add `Live` / `Pilot` / `Coming Soon` status badges on industry cards

File: `portfolio_site/src/pages/Products.tsx`

- [ ] Add **sticky industry tab bar** at top (Retail, Construction, Warehouse…)
- [ ] Group detections under their parent industry tab
- [ ] Add status badges per detection card

---

### PHASE 9 — Deployment / Docker

- [ ] Update `docker-compose.prod.yml` — add model volume mount:
  ```yaml
  backend:
    volumes:
      - backend_alert_images:/app/alert_images
      - ./backend/model:/app/model
  ```
- [ ] Update `backend/Dockerfile` — copy model directory:
  ```dockerfile
  COPY model/ /app/model/
  ```
- [ ] Create production `.env` with real keys:
  - `SECRET_KEY`, `DATABASE_URL`, `POSTGRES_PASSWORD`
  - `CORS_ORIGINS` = your production domain
  - `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`
  - `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`

---

### PHASE 10 — Testing & Validation

- [ ] Test **shoplifting detection** end-to-end (baseline — verify v5 hardening eliminates false positives)
- [ ] Test **PPE detection** with a construction video
- [ ] Test **fall detection** with a falling-person test video
- [ ] Test **queue management** with zone_type = "queue" and threshold = 3
- [ ] Test **restricted zone** breach alert
- [ ] Test **crowd density** alert with area_m2 + density_threshold
- [ ] Validate:
  - Dashboard shows all new detection counts
  - Camera list UI shows `industry_mode` column
  - Creating a camera → industry dropdown appears
  - Detection features manager shows 15+ detection types
  - Alerts page filters by new types

---

### PHASE 11 — Business Readiness

- [ ] Record a **demo video** showing multi-industry capabilities
- [ ] Update `Documents/09_Sales_Pitch_Deck.md` with new industries
- [ ] Update `Documents/06_Product_Overview.md` with full detection list
- [ ] Update `Documents/11_Pricing_Sheet.csv` with industry-specific tiers
- [ ] Prepare **test videos** for each industry:
  - Retail: Shoplifting scenario
  - Construction: Workers without hard hats
  - Warehouse: Forklift near pedestrian
  - Healthcare: Patient fall simulation
- [ ] Set up **Telegram bot** for real-time alert notifications
- [ ] Configure **SMTP** for email alert delivery
- [ ] Create **3 demo company accounts** (Retail, Construction, Healthcare)

---

## Summary: Priority Order

> The core platform is COMPLETE. Remaining work is operational:

1. **Phase 2** → Download PPE model from Roboflow (30 min, manual)
2. **Phase 10** → End-to-end testing (60 min)
3. **Phase 8** → Portfolio site sync (30 min)
4. **Phase 9** → Docker/deployment (30 min)
5. **Phase 11** → Business readiness (ongoing)
