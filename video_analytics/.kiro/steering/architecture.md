# Architecture & Pipeline

## 7-Step Detection Pipeline (per frame)
```
Frame → YOLO (COCO + Shoplifting) → ByteTrack (IDs) → Pose (MediaPipe) → Merge (PersonRegistry) → Logic Engine → Alerts
```

### Step 2: YOLO Models
| Model | File | Classes | Purpose |
|-------|------|---------|---------|
| COCO YOLOv8n | yolov8n.pt | person, phone(67) | Phone/discussion/presence |
| YOLOv8n-Pose | yolov8n-pose.pt | 17 keypoints | Pose estimation |
| shoplifting_focused | detect/shoplifting_focused/weights/best.pt | 0=Normal, 1=Shoplifting | PRIMARY shoplifting |
| v1i_shoplifting | detect/v1i_shoplifting/weights/best.pt | 7 classes | Fallback shoplifting |
| PPE | model/ppe_yolov8.pt | hard hat, vest, violations | Construction safety |

### Step 3: ByteTrack
- File: `services/bytetrack_tracker.py`
- Class: `MultiCameraTracker` → per-camera `CameraTracker`
- Assigns persistent `person_id` across frames
- IOU + centroid matching, Kalman-like EMA smoothing
- `MAX_AGE=30` frames before track deletion

### Step 4: Pose (MediaPipe)
- File: `services/pose_analyzer.py`
- Runs every `pose_every_n_frames=3` frames
- ROI-based: crops each tracked person box, runs MediaPipe Pose lite
- Detects: `hand_to_shelf`, `hand_to_body`, `bending`, `crouching`, `suspicious_posture`

### Step 5: PersonRegistry
- File: `services/person_registry.py`
- Key: `{camera_id}_{person_id}`
- Stores: bbox, YOLO classes, pose keypoints, actions, zone dwell, risk scores
- Auto-cleanup after 120s unseen

### Step 6: Behavior Engine
- File: `services/behavior_engine.py`
- Rules: shoplifting_risk, loitering, suspicious_behavior
- Thresholds: `SHOPLIFTING_COMBINED_RISK_THRESHOLD=0.65`, `LOITERING_THRESHOLD_SECONDS=60`
- Cooldowns: 30s shoplifting, 60s loitering, 30s suspicious

### Step 7: Alert Flow
```
BehaviorEngine.process_batch() 
  → results['alerts'].append(alert_data)
  → integrated_detection_service._emit_alert(alert_data)
  → alert_callback(alert_data)  [registered in main.py lifespan]
  → asyncio.run_coroutine_threadsafe(store_alert_in_db(alert_data), loop)
  → Alert saved to DB with captured image
```

## Detection Worker Architecture
```
Camera Stream (RTSP) 
  → _grab_loop (1 FPS per camera, daemon thread)
  → _infer_queue (maxsize=20)
  → _inference_worker (2 workers, global _inference_lock)
  → integrated_detection_service.process_frame()
  → latest_results cache (read by stream endpoint)
```

## Shoplifting AR Pipeline
```
frame_score = Σ(W_SHOPLIFTING × conf) - Σ(W_NORMAL_PENALTY × conf)
h[t] = 0.55 × h[t-1] + 0.45 × frame_score
E[t] = 0.80 × E[t-1] + 0.65 × max(h[t], 0)
Alert fires when: E ≥ 2.5 for ≥ 1.0 seconds, cooldown 30s
```

## Auto-Trainer
- Triggered ONLY by manual human approval (never auto)
- Positive: `approve_confirmation()` → saves frame + original labels
- Negative: `reject_confirmation()` → saves frame with Shoplifting→Normal remap
- Threshold: 30 samples → fine-tune 10 epochs from current best.pt
- Hot-swap: new weights loaded live, no restart needed
