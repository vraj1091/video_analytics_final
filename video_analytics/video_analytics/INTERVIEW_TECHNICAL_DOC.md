# EyeSpot Video Analytics - Technical Interview Guide

## 1. What This Project Is

This project is a full-stack AI video analytics platform for real-time CCTV monitoring. It is designed as a multi-tenant security and retail intelligence system where companies can onboard cameras, enable different AI detection modules, monitor live streams, review alerts, and analyze suspicious behavior over time.

At a high level, it combines:

- A React/Vite operations dashboard for admins and super admins
- A FastAPI backend with JWT auth and multi-tenant APIs
- A real-time camera runtime built on OpenCV
- A background inference pipeline that runs YOLO, pose analysis, tracking, and rule engines
- A persistence layer for alerts, behavior events, retail intelligence, and portfolio leads
- A second React-based portfolio/marketing site with editable content and lead capture

## 2. 60-Second Interview Answer

You can say this directly:

"This project is an AI-powered video analytics platform built for security monitoring and retail intelligence. The frontend is a React and Vite dashboard, and the backend is FastAPI with async SQLAlchemy. Cameras are stored in the database, started through the API, and then managed by a background camera service using OpenCV. Frames are sampled into a shared inference queue, where a detection worker runs YOLO-based inference, pose analysis, tracking, and rule-based behavior detection. The system supports core detections like phone usage, discussion, absence, weapon detection, mask violation, criminal watchlist matching, shoplifting detection, and also retail intelligence features like subject tracking, incidents, and watchlists. Alerts and events are persisted in the database and shown live in the dashboard through MJPEG streaming plus polling APIs. It also supports production deployment with Postgres and distributed camera workers." 

## 3. Architecture Overview

### Main layers

1. Presentation layer
- Main dashboard app in `frontend/`
- Portfolio and lead-gen site in `portfolio_site/`

2. API layer
- FastAPI app in `backend/app/main.py`
- Modular route files under `backend/app/routes/`

3. Runtime and inference layer
- Camera connection/runtime in `backend/app/services/camera_service.py`
- Background frame queue and worker pool in `backend/app/services/detection_worker.py`
- Unified detection orchestration in `backend/app/services/integrated_detection_service.py`

4. Domain logic layer
- Alerting, behavior intelligence, retail intelligence, shoplifting review/training
- Company permissions and multi-tenant scoping

5. Data layer
- SQLAlchemy async models in `backend/app/models/`
- SQLite for local/dev, PostgreSQL for production

### Real system flow

```text
React Dashboard
    -> FastAPI routes
        -> SQLAlchemy models / DB
        -> Camera runtime
            -> OpenCV VideoCapture
            -> background grab threads
            -> shared inference queue
            -> detection worker pool
            -> integrated detection service
                -> YOLO person / pose
                -> shoplifting model
                -> weapon model
                -> mask detection
                -> criminal face matching
                -> ByteTrack
                -> pose analyzer
                -> behavior engine
                -> retail intelligence persistence
            -> alert callbacks
            -> alerts / behavior events / retail incidents
    -> frontend polling + MJPEG live stream rendering
```

## 4. Backend Stack

### Frameworks and libraries

- FastAPI for REST API
- SQLAlchemy 2 async for ORM/database access
- Pydantic for request/response schemas and settings
- JWT auth via `python-jose`
- BCrypt for password hashing
- OpenCV for video stream handling and image processing
- Ultralytics YOLO models for inference
- Torch/Torchvision for model execution
- MediaPipe plus OpenCV-based heuristics for pose/face support

### Backend entry point

- `backend/run.py` starts `app.main:app`
- `backend/app/main.py` configures:
  - environment loading
  - database init
  - model loading
  - alert callbacks
  - camera restoration/reconciliation
  - CORS
  - route mounting
  - health and root endpoints

### Startup behavior

On startup the backend does the following:

1. Loads environment variables and app settings
2. Initializes database tables and SQLite migrations in `backend/app/database.py`
3. Enables WAL mode for SQLite to reduce lock issues in local multi-camera usage
4. Loads base detection models
5. Starts the shared detection worker if camera processing is enabled
6. Restores active cameras owned by the current worker node
7. Registers alert callbacks so detections are persisted automatically

## 5. Multi-Tenancy and Access Control

The platform is designed for multiple client companies inside one deployment.

### Core entities

- `User` belongs to a company and can be super admin or company admin
- `Company` owns cameras and has feature permissions
- `Camera` may belong to a company and stores per-camera feature toggles

### Security model

- Login returns a JWT access token
- Token is stored in frontend localStorage
- Protected API routes use `get_current_user` and `get_current_active_user`
- Super admins can see all companies/cameras
- Company admins are scoped to their company plus some local SQLite fallback behavior for demo installs

### Feature gating

Feature access is enforced at two levels:

1. Company-level permissions
- Example: company may enable or disable weapon detection or shoplifting

2. Camera-level toggles
- Example: a company may have shoplifting enabled, but only specific cameras use it

The runtime payload in `backend/app/services/camera_runtime.py` computes the final effective settings by combining both levels.

## 6. Camera Runtime and Real-Time Processing

This is one of the most important technical areas to explain in an interview.

### Camera lifecycle

1. User creates a camera record through `/api/cameras`
2. User starts the camera through `/api/cameras/{id}/start`
3. Backend marks the camera active and starts camera processing
4. `camera_service` creates a `CameraStream`
5. `detection_worker` registers the camera with zones and effective settings

### `CameraService`

Implemented in `backend/app/services/camera_service.py`.

Responsibilities:

- Manage OpenCV `VideoCapture` for RTSP, USB, file, or HTTP streams
- Keep a background read loop per camera
- Reconnect on failure with retry logic
- Maintain latest frame in memory
- Expose frames for MJPEG streaming and snapshots

Important design detail:

- RTSP connection attempts are throttled with a semaphore so too many cameras do not connect at once and crash FFmpeg/OpenCV.

### `DetectionWorker`

Implemented in `backend/app/services/detection_worker.py`.

This is a scalable CPU-safe design:

- One lightweight grab thread per camera
- A shared inference queue for all cameras
- A small fixed worker pool
- A global inference lock around YOLO calls

Why the global lock exists:

- The code explicitly assumes CPU YOLO inference is not thread-safe in this deployment profile
- Running multiple YOLO inferences simultaneously can cause memory issues or instability
- So the system sacrifices some raw throughput for stability and predictable behavior

Key tunings from the code:

- Camera grab loop submits about 1 frame per second into inference
- Frames are resized before inference to reduce compute cost
- Latest results are cached per camera
- Stream and snapshot endpoints read cached results instead of re-running heavy inference

This is a strong interview point because it shows operational thinking, not just model integration.

## 7. Detection Pipeline

### Base detection service

Implemented in `backend/app/services/detection_service.py`.

Responsibilities:

- Load the main YOLO person model
- Load the YOLO pose model
- Run classic system detections:
  - phone usage
  - phone talking
  - discussion/grouping
  - presence or absence in zones

It keeps temporal trackers for each detection type so alerts are not triggered from a single noisy frame.

### Integrated detection service

Implemented in `backend/app/services/integrated_detection_service.py`.

This is the brain of the system. It orchestrates:

- Base person and pose detections
- Shoplifting detection
- Weapon detection
- Mask detection
- Criminal/watchlist detection
- ByteTrack person tracking
- Pose analysis
- Person registry updates
- Behavior engine event generation
- Retail intelligence persistence
- PPE, fall, and zone-intelligence features for multi-industry use cases

### Processing sequence

A simplified flow inside `process_frame(...)` is:

1. Run base person detections
2. Optionally run shoplifting, weapon, mask, and criminal modules
3. Track persons across frames with ByteTrack
4. Optionally run pose estimation
5. Merge detections and track IDs into persistent person records
6. Run rule-based behavior intelligence
7. Persist behavior events and retail incidents
8. Emit alerts through callbacks
9. Return a rich result object used by the frontend and snapshot/stream overlay renderer

## 8. Specialized Detection Modules

### A. Shoplifting detection

Files:

- `backend/app/services/shoplifting_detection.py`
- `backend/app/routes/shoplifting.py`
- `backend/app/services/auto_trainer.py`

This is not a simple binary classifier. It is a more advanced temporal shoplifting pipeline.

The code shows:

- A custom YOLO model with 6 classes:
  - bag
  - product
  - product-picked
  - regular
  - shoplifting
  - shopping-cart

- Multi-stage scoring:
  - raw inference
  - class confidence gates
  - spatial context scoring
  - autoregressive temporal evidence accumulation
  - sustained confirmation threshold before alert

- Tracker-assisted verification:
  - shoplifting boxes are matched against real tracked persons
  - continuity and repeated evidence are required

- Human-in-the-loop review:
  - borderline detections are saved into `pending_reviews/`
  - operators can approve, reject, mark false positive, or dismiss

- Continuous learning:
  - approved and rejected samples are written into `training_data/`
  - `AutoTrainer` can fine-tune the model incrementally
  - false positives are remapped to "Regular" to teach the model what not to flag

This is one of the strongest parts of the project because it combines CV, temporal logic, manual review, and active learning.

### B. Behavior intelligence

Files:

- `backend/app/services/behavior_engine.py`
- `backend/app/services/pose_analyzer.py`
- `backend/app/services/person_registry.py`
- `backend/app/routes/behavior_analytics.py`

The behavior engine converts raw detection plus pose signals into higher-level events:

- shoplifting risk
- loitering
- suspicious behavior
- queue buildup

Important engineering details:

- Multi-signal corroboration is required
- Minimum track age prevents alerts on very short or unstable tracks
- Temporal decay reduces stale evidence
- Cooldowns prevent duplicate alert spam
- Pose confidence thresholds reduce false positives

This means the system is not just "detect object in frame"; it reasons over time per tracked person.

### C. Retail intelligence

Files:

- `backend/app/services/retail_intelligence_service.py`
- `backend/app/routes/retail_intelligence.py`
- `backend/app/models/retail_intelligence.py`

This layer turns camera tracking into persistent customer/security intelligence:

- `RetailSubject`: canonical identity-like tracked subject
- `RetailVisit`: one store visit/session
- `RetailTrack`: per-camera track during a visit
- `RetailIncident`: suspicious or confirmed incidents
- `RetailWatchlistEntry`: watch/blacklist decisions

It also computes policy-style outputs such as:

- risk score
- priority score
- recommended action
- watchlist escalation

This makes the project look like a product platform rather than only a detection demo.

### D. Weapon detection

File:

- `backend/app/services/weapon_detection.py`

It uses a dedicated YOLO weapon model, detects firearm and melee classes, validates boxes, and associates weapons with nearby persons. Alerts require stronger evidence and include cooldown logic.

### E. Criminal/watchlist detection

File:

- `backend/app/services/criminal_detection.py`

This module combines:

- face detection
- face recognition/watchlist matching
- fallback detectors like Haar/SSD
- optional behavior heuristics for suspicious activity

### F. Mask detection

File:

- `backend/app/services/mask_detection_service.py`

This is a lighter-weight heuristic module:

- Haar face detection
- lower-face texture/color analysis
- confidence filtering

It is less ML-heavy than YOLO modules but still integrated into alerting.

### G. Multi-industry modules

Files:

- `backend/app/services/ppe_detection_service.py`
- `backend/app/services/fall_detection_service.py`
- `backend/app/services/zone_intelligence_service.py`
- `backend/app/services/industry_config.py`

These extend the platform beyond retail:

- PPE compliance
- fall detection
- queue overflow
- restricted zone breach
- crowd density
- counting
- patient/healthcare monitoring patterns

## 9. Alerts and Evidence

### Alert persistence

Files:

- `backend/app/models/alert.py`
- `backend/app/services/alert_service.py`
- `backend/app/routes/alerts.py`

Alert fields include:

- camera id
- alert type
- severity
- status
- message
- confidence
- duration
- image path
- optional person/zone metadata

### Captured evidence images

When an alert is generated:

- The system tries to grab the current frame from the camera
- Reuses cached worker results when possible
- Draws detection overlays plus a highlighted alert banner
- Saves an annotated image to `backend/alert_images`

The image is then served through `/alert-images/{filename}`.

This is a very practical feature because it creates audit-friendly visual evidence.

## 10. Database Model

### Main operational tables

- `users`
- `companies`
- `cameras`
- `detection_zones`
- `detection_settings`
- `alerts`
- `behavior_events`

### Retail intelligence tables

- `retail_subjects`
- `retail_visits`
- `retail_tracks`
- `retail_incidents`
- `retail_watchlist_entries`

### Portfolio/business tables

- `portfolio_content`
- `portfolio_leads`

### Local vs production database

Local/dev:

- SQLite with async driver
- WAL mode enabled automatically
- some startup migrations are applied manually in code

Production:

- PostgreSQL via `asyncpg`
- Docker compose production files assume Postgres

## 11. API Surface

Main route groups in `backend/app/routes/`:

- `/api/auth` - login, current user, logout
- `/api/companies` - company and admin management
- `/api/cameras` - camera CRUD, start, stop, status, test
- `/api/stream` - MJPEG stream, snapshot, detection payloads
- `/api/alerts` - alert listing, stats, analytics, acknowledge/resolve
- `/api/zones` - detection zone management
- `/api/settings` - global detection and notification settings
- `/api/dashboard` - dashboard cards and system status
- `/api/shoplifting` - pending confirmations, AR state, video analysis, training status
- `/api/behavior` - tracked persons, event history, heatmaps, webhook status
- `/api/retail` - overview, subjects, incidents, watchlist, model status
- `/api/portfolio` - editable portfolio content and lead capture
- `/api/industry` - industry-specific feature metadata

## 12. Frontend Architecture

### Main dashboard app

Folder:

- `frontend/`

Tech stack:

- React 18
- Vite
- TypeScript
- Tailwind CSS
- Axios
- React Router

### Frontend structure

Key files:

- `frontend/src/App.tsx` - route wiring and lazy loading
- `frontend/src/api/index.ts` - API client and auth interceptors
- `frontend/src/components/ProtectedRoute.tsx` - route guard
- `frontend/src/pages/` - feature pages

Main pages:

- `Login`
- `Dashboard`
- `Cameras`
- `Monitoring`
- `Alerts`
- `Analytics`
- `Settings`
- `ShopliftingAnalysis`
- `BehaviorIntelligence`
- `RetailIntelligence`
- `SuperDashboard`

### Live UI strategy

The frontend does not depend on complex WebRTC or socket infrastructure. It mainly uses:

- MJPEG stream endpoints for live camera visuals
- lightweight polling for detection JSON, alerts, analytics, and event lists

Examples:

- Monitoring page loads `/api/stream/{cameraId}?with_detections=true`
- Detection summaries are fetched from `/api/stream/{cameraId}/detections`
- Behavior and retail pages poll specialized APIs at short intervals

### Auth flow

- Login API returns JWT plus user object
- Frontend stores both in localStorage
- Axios interceptor attaches `Authorization: Bearer <token>`
- On 401, frontend clears auth and redirects to login

### Role-based UI

- Super admins manage companies and global features
- Company admins see scoped cameras, alerts, and analytics

## 13. Portfolio Site

Folder:

- `portfolio_site/`

This is a separate React app used as the marketing/product website.

Features:

- public pages like Home, About, Products, Pricing, Contact, Book Demo
- hidden admin panel for editing site content
- remote content sync from backend portfolio APIs
- lead submission forms

Backend support:

- `backend/app/routes/portfolio.py`
- stores editable content in `portfolio_content`
- stores lead submissions in `portfolio_leads`
- optionally sends lead emails via SMTP

There is also a fallback lightweight Node server in:

- `portfolio_site/mini_api/server.mjs`

That is useful for simpler deployments when the full backend is not used for portfolio sync.

## 14. Deployment and Scaling

### Local development

Backend:

```powershell
cd video_analytics\backend
python run.py
```

Frontend:

```powershell
cd video_analytics\frontend
npm run dev
```

### Production deployment

Main deployment files:

- root `docker-compose.yml`
- `video_analytics/docker-compose.prod.yml`
- `backend/render.yaml`
- `DEPLOYMENT.md`

Production architecture:

- FastAPI backend
- PostgreSQL database
- React frontend served by Nginx
- optional worker split for distributed processing

### Distributed worker model

Files:

- `backend/app/services/camera_sharding.py`
- `video_analytics/docker-compose.scale.yml`

Scaling strategy:

- API node can run in API-only mode
- worker nodes run camera processing
- camera ownership is deterministic by `camera_id % number_of_nodes`
- reconciliation loop starts only the cameras owned by each worker

This is a nice incremental scaling pattern for a compute-heavy video system.

## 15. Engineering Strengths

These are very good points to say in an interview.

### Strength 1: Real-time pipeline is production-aware

The project does not just run inference in the request thread. It has:

- background frame grabbing
- queue-based inference
- result caching
- safe CPU serialization
- reconnect logic

### Strength 2: Strong false-positive reduction mindset

Across the codebase you can see:

- sustained thresholds
- temporal evidence accumulation
- cooldowns
- minimum track age
- confirmation counts
- tracker-based verification
- human review queue for shoplifting

### Strength 3: Clear productization

This is not just a research demo. It includes:

- users and companies
- role-based access
- feature permissions
- dashboard analytics
- lead capture
- deployment configs
- scaling story

### Strength 4: Domain expansion

The same core runtime supports:

- retail
- security
- healthcare
- construction
- warehouse
- smart-city style use cases

## 16. Tradeoffs and Honest Limitations

If the interviewer asks what you would improve, say this confidently.

### Current tradeoffs

1. CPU safety over throughput
- The global inference lock improves stability but limits parallel model execution

2. Polling plus MJPEG instead of WebRTC
- Simpler to implement and debug
- Less efficient at large scale

3. Some modules are heuristic-based
- Mask detection and some fall logic are lighter-weight and not as robust as dedicated deep models

4. Migrations are code-driven
- Local SQLite migrations are handled manually in startup code, not via Alembic

5. Mixed product plus experimental assets
- The repo contains trained weights, data, prototypes, and production code together
- A future cleanup could separate app code, ML assets, and business docs more cleanly

### Good improvement ideas

- move heavy inference into separate model-serving workers
- replace MJPEG with WebRTC for efficient live viewing
- add Redis/Celery or Kafka for background jobs and alert workflows
- add Alembic for schema migrations
- add object storage for alert images and evidence
- add observability with Prometheus/Grafana and structured logging

## 17. Best Files to Mention in the Interview

If someone asks "where is that implemented?", mention these:

- Backend entry: `backend/app/main.py`
- DB/session config: `backend/app/database.py`
- Camera runtime: `backend/app/services/camera_service.py`
- Worker queue: `backend/app/services/detection_worker.py`
- Unified detection: `backend/app/services/integrated_detection_service.py`
- Shoplifting logic: `backend/app/services/shoplifting_detection.py`
- Behavior rules: `backend/app/services/behavior_engine.py`
- Retail intelligence: `backend/app/services/retail_intelligence_service.py`
- Auth/JWT: `backend/app/utils/auth.py`
- Main frontend router: `frontend/src/App.tsx`
- Frontend API client: `frontend/src/api/index.ts`
- Portfolio backend API: `backend/app/routes/portfolio.py`

## 18. 2-Minute Technical Explanation

Use this when the interviewer says, "Explain the architecture technically."

"The system is built as a full-stack multi-tenant AI video analytics platform. On the frontend side, there is a React and Vite dashboard that supports login, camera management, monitoring, alerts, analytics, behavior intelligence, and retail intelligence. The frontend talks to a FastAPI backend through an Axios API layer with JWT authentication.

On the backend, FastAPI exposes modular route groups for cameras, alerts, streaming, settings, companies, shoplifting, behavior analytics, retail intelligence, and portfolio leads. The database layer uses async SQLAlchemy, with SQLite for local development and PostgreSQL for production. Multi-tenancy is handled using company-level ownership and feature permission flags, so super admins can manage all companies and company admins are scoped to their own data.

The real-time part works through a camera runtime service built on OpenCV. Each camera has a lightweight frame reader thread, and frames are pushed into a shared inference queue. A background detection worker consumes frames and runs inference through an integrated detection service. That service combines person detection, pose estimation, shoplifting detection, weapon detection, mask detection, criminal watchlist matching, ByteTrack-based person tracking, pose-based action analysis, and a rule-based behavior engine. Alerts are persisted to the database with captured evidence images, and the frontend shows them using live MJPEG streams plus polling APIs.

One advanced part is the shoplifting pipeline. It uses a custom YOLO model, temporal evidence accumulation, tracker-based verification, a manual review queue, and an auto-trainer that can fine-tune on approved or rejected samples. So overall, the project is not just object detection, but an end-to-end product that covers real-time video ingestion, inference orchestration, rule-based intelligence, persistence, and operator workflows." 

## 19. Likely Interview Questions and Good Answers

### Q1. How is real-time processing handled without blocking the API?

Answer:

"The API thread does not run heavy inference directly. Cameras are handled by a background camera service, and inference is done by a shared detection worker with a queue. The API mostly reads cached results, so endpoints stay responsive."

### Q2. How does the project reduce false positives?

Answer:

"It uses multiple layers of filtering: confidence thresholds, consecutive-frame confirmation, temporal evidence accumulation, tracker-based verification, minimum track age, cooldowns, and in the shoplifting flow even human review plus retraining."

### Q3. How is multi-tenancy implemented?

Answer:

"Users and cameras are associated with companies. Super admins can access everything, while company admins are scoped to their own company. Feature permissions are enforced both at company level and camera level."

### Q4. How does the system scale when the number of cameras grows?

Answer:

"There is already a distributed worker design. Camera ownership is deterministically sharded across worker nodes, so the API can stay lightweight while dedicated worker containers process camera streams."

### Q5. What are the most advanced modules in this project?

Answer:

"The strongest modules are the integrated detection service, the behavior intelligence engine, the retail intelligence persistence layer, and the shoplifting pipeline with human review and auto-training."

## 20. Final Summary

If you want one final line to remember:

"This project is a full-stack, multi-tenant, real-time AI video analytics platform that combines computer vision, person tracking, behavior intelligence, alerting, and operator dashboards into a production-oriented surveillance and retail security product."
