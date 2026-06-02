# Backend Services Map

## services/ directory — what each file does

### Core Detection Pipeline
| File | Class/Function | Purpose |
|------|---------------|---------|
| `integrated_detection_service.py` | `IntegratedDetectionService` | **Main orchestrator** — runs all 7 pipeline steps per frame |
| `detection_service.py` | `DetectionService` | COCO YOLO — phone, discussion, presence detection |
| `detection_worker.py` | `DetectionWorker` | Frame grabber + inference worker pool, result cache |
| `camera_service.py` | `CameraService`, `CameraStream` | RTSP/USB/file stream management |
| `camera_runtime.py` | `start_camera_processing()` | Builds camera settings dict, starts stream + worker |
| `camera_sharding.py` | `CameraSharding` | Distributed worker node assignment (single node by default) |

### Shoplifting
| File | Class | Purpose |
|------|-------|---------|
| `shoplifting_detection.py` | `ShopliftingDetectionService` | AR pipeline, pending queue (disk-persisted), draw_detections |
| `auto_trainer.py` | `AutoTrainer` | Collects human-approved samples, triggers fine-tuning |

### Behavior Intelligence
| File | Class | Purpose |
|------|-------|---------|
| `bytetrack_tracker.py` | `MultiCameraTracker` | Assigns persistent person IDs across frames |
| `pose_analyzer.py` | `PoseAnalyzer` | MediaPipe pose on person ROIs, action detection |
| `person_registry.py` | `PersonRegistry` | Unified per-person data store (in-memory) |
| `behavior_engine.py` | `BehaviorEngine` | Rule-based: shoplifting_risk, loitering, suspicious_behavior |
| `webhook_alerter.py` | `WebhookAlerter` | Telegram/webhook notifications, recent alert buffer |

### Industry-Specific
| File | Class | Purpose |
|------|-------|---------|
| `ppe_detection_service.py` | `PPEDetectionService` | Hard hat/vest detection (needs ppe_yolov8.pt) |
| `fall_detection_service.py` | `FallDetectionService` | Trajectory-based fall detection (no extra model) |
| `zone_intelligence_service.py` | `ZoneIntelligenceService` | Queue, restricted zone, crowd density, counting, tailgating |
| `industry_config.py` | `INDUSTRY_CONFIG` dict | 8 industry definitions with features/models/widgets |

### Other Detections
| File | Class | Purpose |
|------|-------|---------|
| `weapon_detection.py` | `WeaponDetectionService` | Firearm/melee weapon detection |
| `mask_detection_service.py` | `MaskDetectionService` | Mask compliance detection |
| `criminal_detection.py` | `CriminalDetectionService` | Face recognition against criminal database |
| `face_recognition_service.py` | `FaceRecognitionService` | Face embedding + matching |
| `ssd_face_detector.py` | `SSDFaceDetector` | OpenCV SSD face detection |

### Advanced/SaaS
| File | Class | Purpose |
|------|-------|---------|
| `autonomous_ops_service.py` | `AutonomousOpsService` | Fuses all data → command center payload |
| `retail_intelligence_service.py` | `RetailIntelligenceService` | Subject profiles, visits, incidents, watchlist |
| `alert_service.py` | `AlertService` | CRUD for alerts, stats, recent alerts |

## Singleton Pattern
All services use module-level singletons:
```python
_service = None
def get_service() -> ServiceClass:
    global _service
    if _service is None:
        _service = ServiceClass()
    return _service
```
Lazy initialization — services only load when first camera with that feature starts.

## IntegratedDetectionService.__init__ initializes:
```python
self._tracker = get_tracker()                    # ByteTrack
self._pose_analyzer = get_pose_analyzer()        # MediaPipe
self._person_registry = get_person_registry()    # PersonRegistry
self._behavior_engine = get_behavior_engine()    # BehaviorEngine
self._webhook_alerter = get_webhook_alerter()    # Webhooks
self._zone_service = get_zone_intelligence_service()
self._fall_service = get_fall_detection_service()
# Lazy (initialized on first use):
self.weapon_service = None
self.mask_service = None
self.criminal_service = None
self.shoplifting_service = None
self.ppe_service = None
```

## main.py lifespan startup sequence
```
1. set_alert_loop(asyncio.get_running_loop())   # capture loop for cross-thread alerts
2. await init_db()                               # create tables + startup data fix
3. detection_service.load_models()              # load COCO + pose YOLO
4. detection_service.add_alert_callback(cb)     # register DB save callback
5. integrated_detection_service.add_alert_callback(cb)
6. detection_worker.start()                     # start 2 inference workers
7. _reconcile_owned_cameras_once()              # restore ACTIVE cameras from DB
8. asyncio.create_task(_camera_reconciler_loop) # 15s reconcile loop
```
