# API Routes Reference

## Base URL: http://localhost:8000/api

## Auth
```
POST /auth/login          body: {email, password} → {access_token, token_type, user}
POST /auth/logout
GET  /auth/me             → current user
```

## Cameras
```
GET    /cameras                    → {cameras[], total, active_count}
POST   /cameras                    body: CameraCreate → CameraResponse
PUT    /cameras/{id}               body: CameraUpdate → CameraResponse
DELETE /cameras/{id}
POST   /cameras/{id}/start         → starts stream + detection worker
POST   /cameras/{id}/stop
GET    /cameras/{id}/status        → {stream_running, is_connecting, fps, error}
POST   /cameras/test               body: {source, camera_type} → {success, frame_width, fps}
```

## Alerts
```
GET  /alerts                       params: camera_id, alert_type, status, severity, limit, offset
GET  /alerts/{id}
POST /alerts/{id}/acknowledge
POST /alerts/{id}/resolve
POST /alerts/acknowledge-all
GET  /alerts/analytics             params: days → full analytics payload
GET  /alerts/stats
```

## Stream
```
GET  /stream/{camera_id}           MJPEG stream, params: with_detections=true
GET  /stream/{camera_id}/raw       raw MJPEG no overlays
GET  /stream/{camera_id}/snapshot  single JPEG frame
GET  /stream/{camera_id}/detections → latest cached detection results
WS   /stream/{camera_id}/ws        WebSocket stream
```

## Shoplifting
```
GET  /shoplifting/pending                          → pending review frames
POST /shoplifting/confirm/{id}/approve             → positive training sample
POST /shoplifting/confirm/{id}/false-positive      → negative training sample
POST /shoplifting/confirm/{id}/dismiss             → skip, no training
POST /shoplifting/analyze-upload   file upload     → video analysis result
POST /shoplifting/analyze-video    body: {video_path} → video analysis result
GET  /shoplifting/state/{camera_id}                → AR state {evidence, hidden_state}
GET  /shoplifting/training/status                  → {total_samples, progress_pct, runs[]}
POST /shoplifting/training/force                   → trigger immediate retrain
```

## Behavior Analytics
```
GET  /behavior/stats                               → {tracker_stats, registry_stats, engine_stats}
GET  /behavior/tracked-persons                     → all tracked persons
GET  /behavior/tracked-persons/{camera_id}         → persons for one camera
GET  /behavior/events/history      params: limit, camera_id, event_type
GET  /behavior/events/recent       params: limit, camera_id
GET  /behavior/events/stats        params: days
POST /behavior/events/{id}/resolve
GET  /behavior/heatmap/{camera_id} params: grid_size
GET  /behavior/webhook-status
POST /behavior/test-webhook
```

## Autonomous Ops
```
GET  /ops/autonomous               params: scenario, selected_zone_id, crowd_load, staff_coverage, auto_dispatch
POST /ops/autonomous/simulate      body: AutonomousOpsControls
```

## Industry
```
GET  /industry/list                → all 8 industries with config
GET  /industry/{mode}/features     → feature toggles for industry
```

## Companies (superadmin only)
```
GET    /companies
POST   /companies
GET    /companies/{id}
PUT    /companies/{id}
DELETE /companies/{id}
POST   /companies/{id}/admins      → create company admin user
GET    /companies/{id}/admins
```

## Dashboard
```
GET /dashboard/stats               → DashboardStats (cameras, alerts, recent_alerts)
GET /dashboard/status              → SystemStatus (models_loaded, gpu, uptime)
```

## Zones
```
GET    /zones                      params: camera_id
POST   /zones
PUT    /zones/{id}
DELETE /zones/{id}
```

## Key Response Patterns
- All list endpoints return `{items[], total}`
- Cameras list: `{cameras[], total, active_count}`
- Alerts list: `{alerts[], total, new_count, acknowledged_count}`
- Stream detections: `{status, detections{persons_count, phone_detections, discussions, zone_statuses, alerts}, shoplifting_detection, has_shoplifting}`

## Auth Header
```
Authorization: Bearer <JWT token>
Token stored in: localStorage.getItem('authToken')
Token expiry: 7 days
```

## CORS
- `allow_origins=["*"]` — all origins allowed (ngrok compatible)
- `redirect_slashes=False` — prevents 307 that strips Authorization header
