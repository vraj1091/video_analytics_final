# Quick Reference — Agent Cheat Sheet

## "Where is X?" — File Lookup

| What you need | File |
|---------------|------|
| Add a new API route | `backend/app/routes/` + register in `routes/__init__.py` + `main.py` |
| Add a new DB column | `backend/app/models/camera.py` or relevant model, then restart (auto-migrated) |
| Change detection thresholds | `services/shoplifting_detection.py` top constants |
| Change alert cooldowns | `services/behavior_engine.py` top constants |
| Add a new alert type | `models/alert.py` AlertType enum + `main.py` alert_type_map |
| Add a new industry | `services/industry_config.py` INDUSTRY_CONFIG dict |
| Fix camera not showing | Run `fix_permanent.py` from `video_analytics/backend/` |
| Fix login redirect loop | Check `routes/companies.py` — routes must use `""` not `"/"` |
| Add frontend API call | `frontend/src/api/index.ts` |
| Add frontend page | `frontend/src/pages/` + register in `App.tsx` + `CyberLayout.tsx` navItems |
| Change stream FPS/quality | `routes/stream.py` generate_frames_stream() |
| Change grab FPS | `services/detection_worker.py` GRAB_FPS constant |

## Common Tasks

### Add a new detection type
1. Create `services/new_detection_service.py` with singleton `get_new_service()`
2. Add column to `models/camera.py`: `new_detection_enabled = Column(Boolean, default=False)`
3. Add to `services/integrated_detection_service.py` process_frame() — follow existing pattern
4. Add AlertType enum value in `models/alert.py`
5. Add to `main.py` alert_type_map dict
6. Add toggle to `frontend/src/pages/Cameras.tsx`

### Fix "No cameras showing"
```python
# Run from video_analytics/backend/
python fix_permanent.py
# Then restart backend
python run.py
```

### Check what's in the database
```python
# Run from video_analytics/backend/
python check_state.py
```

### Force shoplifting model retrain
```
POST /api/shoplifting/training/force
```

### Test backend imports
```bash
cd video_analytics/backend
python -c "from app.main import app; print('OK')"
```

## Environment
- Python: 3.11
- OS: Windows
- Shell: cmd (bash commands don't work in tools)
- Path issue: workspace has spaces `video_analytics (2)` — `cwd` in tools unreliable
- Frontend build: must run `npm run build` manually in terminal

## Users in DB
| id | username | email | company_id | is_superadmin |
|----|----------|-------|------------|---------------|
| 1  | admin    | -     | NULL       | 1 (superadmin) |
| 2  | admin1   | admin1@demo.com | 1 | 0 |
| 3  | Admin12  | -     | 2          | 0 |

Login: `admin1@demo.com` / `admin123`
After startup fix: admin1 is NOT superadmin → goes to regular dashboard

## Key Constants to Know
```python
# detection_worker.py
GRAB_FPS = 1              # frames per second grabbed per camera
N_INFERENCE_WORKERS = 2   # inference thread pool size
INFER_WIDTH = 640         # resize width before inference
MAX_QUEUE_DEPTH = 20      # drop frames if queue full

# shoplifting_detection.py
INFERENCE_CONF = 0.20     # YOLO confidence gate
SHOPLIFTING_MIN_CONF = 0.30
CONFIRM_THRESHOLD = 2.5   # AR evidence to fire alert
CONFIRM_SUSTAIN_S = 1.0   # seconds above threshold
ALERT_COOLDOWN_S = 30     # seconds between alerts

# auto_trainer.py
RETRAIN_THRESHOLD = 30    # samples before fine-tuning
FEW_SHOT_EPOCHS = 10      # epochs per fine-tune run
FINETUNE_LR = 3e-4        # learning rate
```

## Steering Files Index
| File | Contents |
|------|----------|
| `project-overview.md` | Directory structure, how to run, key facts |
| `architecture.md` | 7-step pipeline, AR formula, ByteTrack, auto-trainer |
| `database-models.md` | All DB tables, columns, relationships, startup fix |
| `api-routes.md` | All API endpoints with params and responses |
| `frontend-pages.md` | All pages, components, routing, CSS variables |
| `services-map.md` | All backend services, what each does, init sequence |
| `known-bugs-fixes.md` | All fixed bugs, gotchas, performance notes |
| `quick-reference.md` | This file — cheat sheet for agents |
