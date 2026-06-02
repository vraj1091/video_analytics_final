# Database Models & Schema

## Database
- Engine: SQLite with WAL mode
- File: `video_analytics/backend/security_system.db`
- ORM: SQLAlchemy async (aiosqlite)
- WAL pragmas set in `init_db()`: journal_mode=WAL, synchronous=NORMAL, cache_size=-32000, busy_timeout=10000

## Startup Data Fix (runs every restart in database.py)
```python
UPDATE cameras SET company_id = NULL          # all cameras visible to all users
UPDATE cameras SET shoplifting_detection_enabled = 1
UPDATE companies SET all_features = 1
UPDATE users SET is_superadmin = 0 WHERE id != 1  # only original admin stays superadmin
```

## Models

### Camera (cameras table)
```
id, name, source, camera_type (rtsp/usb/file/http), status (active/inactive/error)
company_id (NULL = visible to all)
phone_detection_enabled, discussion_detection_enabled, presence_detection_enabled
weapon_detection_enabled, weapon_detection_confidence
mask_detection_enabled, mask_detection_confidence
criminal_detection_enabled, criminal_detection_confidence
shoplifting_detection_enabled, shoplifting_detection_confidence
behavior_tracking_enabled, pose_estimation_enabled
industry_mode (retail/construction/warehouse/healthcare/smart_cities/corporate/education/transportation)
ppe_detection_enabled, fall_detection_enabled, restricted_zone_enabled
forklift_detection_enabled, counting_enabled
patient_monitoring_enabled, aggression_detection_enabled
fire_smoke_detection_enabled, crowd_density_enabled, queue_management_enabled, queue_threshold
location, description, created_at, updated_at, last_active
```

### Alert (alerts table)
```
id, camera_id (FK), alert_type (enum), status (new/acknowledged/resolved/false_positive)
severity (low/medium/high/critical), message, details (JSON string)
person_id, zone_id, duration, confidence, image_path
created_at, acknowledged_at, resolved_at
```

### AlertType enum values
```
phone_usage, phone_talking, discussion, absence, presence, ppe_violation
weapon_detected, mask_violation, shoplifting, criminal_activity
loitering, suspicious_behavior
```

### Company (companies table)
```
id, name, email, phone, address, is_active
phone_detection_enabled, discussion_detection_enabled, presence_detection_enabled
weapon_detection_enabled, mask_detection_enabled, criminal_detection_enabled
shoplifting_detection_enabled, ppe_detection_enabled, fall_detection_enabled
fire_smoke_detection_enabled, queue_management_enabled, crowd_density_enabled
created_at, updated_at
```

### User (users table)
```
id, email, username, full_name, hashed_password (bcrypt)
is_active, is_superadmin, company_id (FK, nullable)
created_at, updated_at
```

### DetectionZone (detection_zones table)
```
id, camera_id (FK), name
coordinates (JSON: {x1, y1, x2, y2} as percentages 0-100)
is_active, is_occupied, was_ever_occupied
current_person_id, last_presence_time, total_absence_time
created_at, updated_at
```

### BehaviorEvent (behavior_events table)
```
id, camera_id (FK), event_type, threat_level, confidence
person_id, message, details (JSON)
shoplifting_risk, suspicion_score, item_interactions, concealment_moves
person_duration, movement_speed, image_path
is_resolved, resolved_by, resolution_notes
created_at, resolved_at
```

## Key Relationships
- Camera → Alert (one-to-many, cascade delete)
- Camera → DetectionZone (one-to-many, cascade delete)
- Camera → BehaviorEvent (backref)
- Company → Camera (one-to-many)
- Company → User (one-to-many)
