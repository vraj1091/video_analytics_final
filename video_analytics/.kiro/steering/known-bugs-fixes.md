# Known Bugs, Fixes & Gotchas

## Critical Fixes Already Applied

### 1. Database "vanishing" (cameras not showing)
**Cause**: cameras had company_id=1 but logged-in user had company_id=2, or NULL mismatch
**Fix**: `database.py` startup fix sets ALL cameras to `company_id=NULL` on every restart
**Also fixed in**: cameras.py, alerts.py, dashboard.py — all use `OR (company_id=user OR company_id IS NULL)`
**alert_service.py**: `get_alert_stats()` and `get_recent_alerts()` also use OR NULL filter

### 2. 307 Redirect losing Authorization header
**Cause**: `/api/companies` route had trailing slash `/companies/` causing 307 redirect
**Fix**: Changed to `@router.get("")` (no slash) + `redirect_slashes=False` on FastAPI app

### 3. Backend startup crash — unicode arrow in code
**Cause**: `→` character (U+2192) in actual Python code (not comment)
**Fix**: Removed from `integrated_detection_service.py` line ~498
**Prevention**: Never use unicode arrows in Python code, only in string literals/comments

### 4. Bounding boxes at wrong position
**Cause**: Detection worker resizes frames to INFER_WIDTH=640 before inference, but stream draws on full-res
**Fix**: `detection_utils.scale_results_to_frame(results, display_w, display_h)` scales all boxes
**Used in**: `stream.py` generate_frames_stream, `main.py` capture_alert_image

### 5. Fall detection method name mismatch
**Cause**: `integrated_detection_service.py` called `_fall_service.detect_fall()` but method is `check_for_falls()`
**Fix**: Changed to `self._fall_service.check_for_falls(camera_id, tracked_persons, pose_results)`

### 6. Shoplifting pending reviews lost on restart
**Cause**: `_pending` dict was in-memory only
**Fix**: `PendingConfirmation` now saves JPEG + JSON to `pending_reviews/` on disk
**Loads on startup**: `_load_pending_from_disk()` in `ShopliftingDetectionService.__init__`

### 7. Skip button not working
**Cause**: Dead code after `return True` in `dismiss_confirmation()` — old reject logic left in
**Fix**: Cleaned up all three methods (approve/dismiss/reject) to be independent

### 8. Auto-training from auto-detections (wrong)
**Cause**: `detect_shoplifting()` was calling `add_confirmed_sample()` on every auto-confirm
**Fix**: Removed. Training ONLY happens via `approve_confirmation()` (human approval)
**Guard**: `add_confirmed_sample()` rejects any source != "manual_approve"

### 9. SQLite "database is locked" under concurrent writes
**Fix**: WAL mode enabled in `init_db()` — journal_mode=WAL, busy_timeout=10000

### 10. Admin1 landing on Super Admin panel
**Cause**: startup fix was setting ALL users to `is_superadmin=1`
**Fix**: Only user id=1 stays superadmin: `UPDATE users SET is_superadmin=0 WHERE id != 1`

## Common Gotchas

### Frontend build path
The workspace path has spaces: `video_analytics (2)/video_analytics/video_analytics/frontend`
The `cwd` parameter in tools doesn't work reliably. Run `npm run build` manually in terminal.
Dev server HMR works — changes are live immediately without rebuild.

### Backend cwd for scripts
Scripts like `check_state.py` must use `os.path.join(os.path.dirname(__file__), 'security_system.db')`
NOT `'security_system.db'` (relative path fails when run from workspace root)

### SQLAlchemy async session
`get_db()` yields session — do NOT call `await session.commit()` in the dependency itself
Only commit in route handlers after writes. Reads auto-rollback (normal, not an error).

### YOLO inference lock
`_inference_lock = threading.Lock()` in `detection_worker.py`
ALL YOLO inference must go through this lock — running 2 models simultaneously causes OOM on CPU

### Camera company_id
Always NULL after startup fix. `_user_can_access_camera()` returns True if `camera.company_id is None`.
Do NOT set cameras to a specific company_id — it will break visibility for other users.

### Alert type mapping
`store_alert_in_db()` in `main.py` maps string → AlertType enum
New alert types must be added to BOTH `AlertType` enum AND the `alert_type_map` dict

### Shoplifting model path priority
1. `detect/shoplifting_focused/weights/best.pt` (PRIMARY — binary Normal/Shoplifting)
2. `detect/v1i_shoplifting/weights/best.pt` (fallback — 7 classes)
After auto-training, `detect/shoplifting_focused/weights/best.pt` is overwritten with new weights

### ByteTrack person boxes
When COCO model finds no persons (shoplifting-only camera), ByteTrack uses shoplifting model boxes as proxies.
Both Normal(0) and Shoplifting(1) detections are people — both fed to tracker.

## Performance Notes
- GRAB_FPS=1 (1 frame/sec per camera) — sufficient for detection
- N_INFERENCE_WORKERS=2 — serialized by global lock anyway
- MAX_QUEUE_DEPTH=20 — drops frames if queue full (normal under load)
- Pose runs every 3rd frame (pose_every_n_frames=3)
- Stream output: 20 FPS, JPEG quality 70
