# Retail Shoplifting System Blueprint

## Purpose

Design a production-grade retail shoplifting platform that:

- reduces false positives and false negatives
- keeps identities consistent across cameras and visits
- links behavior, item movement, and checkout evidence
- supports operator review, retraining, watchlists, and real-time alerts

This blueprint is grounded in the current repo, which already contains:

- a shoplifting detector with autoregressive evidence accumulation
- ByteTrack-style person tracking
- MediaPipe-based pose analysis
- a per-camera person registry and behavior engine
- a manual-review queue plus auto-training flow

## What The Current Repo Already Does Well

- `backend/app/services/integrated_detection_service.py` already fuses person detection, tracking, pose, shoplifting logic, and alert emission.
- `backend/app/services/behavior_engine.py` already uses multi-signal corroboration instead of a single-frame rule.
- `backend/app/services/person_registry.py` already stores per-track movement, pose, zone, and risk context for UI consumption.
- `frontend/src/pages/ShopliftingAnalysis.tsx` and `BehaviorIntelligence.tsx` already provide a usable operator surface for live evidence and event review.

## Root Causes Behind Current Misses And False Alerts

### 1. Identity is still camera-local and session-local

- `person_registry.py` keys people by `camera_id + person_id`, not by a global store identity.
- There is no persistent cross-visit identity table, no embedding gallery, and no cross-camera association service.
- Result: ID fragmentation, broken visit history, weak repeat-offender logic, and unreliable exit correlation.

### 2. The current "face embedding" path is not production-grade

- `face_recognition_service.py` falls back to hand-crafted histogram and edge features instead of a true face-recognition embedding model.
- Result: poor matching under pose change, lighting drift, blur, occlusion, and camera variation.

### 3. The detector has weak item-context classes

- `training_data/training_log.json` shows only `16` total review samples collected so far.
- `detect/shoplifting_allclasses/results.csv` shows weak context-head quality, especially for item-level classes:
  - `product` mAP50-95 about `0.41`
  - `bag` mAP50-95 about `0.60`
  - `cart` mAP50-95 about `0.66`
- Result: unreliable shelf/product context, which makes concealment reasoning unstable.

### 4. Thresholds are tuned for fast demo confirmation rather than retail-grade certainty

- `backend/app/services/shoplifting_detection.py` uses `CONFIRM_THRESHOLD = 1.0` and `CONFIRM_SUSTAIN_S = 0.5`.
- This is responsive, but too permissive for a high-cost accusation workflow.
- Result: higher sensitivity than the rest of the system can safely support.

### 5. Tracking and temporal state can silently contaminate risk

- Before the current patch, shoplifting labels could remain attached to a person after the matched detection disappeared.
- Pose temporal history also needed camera scoping to avoid local ID collisions across cameras.
- Result: inflated risk persistence and operator confusion.

### 6. Database design is event-centric, not identity-centric

- `behavior_events` stores incidents, but the schema lacks durable entities for:
  - person master identity
  - visits
  - embeddings
  - cross-camera track segments
  - item interaction evidence
  - exit validation outcomes
- Result: no durable forensic record for repeat-visitor modeling or blacklist governance.

## Target Architecture

```text
Entry Gate Cameras
  -> face/body quality filter
  -> face embedding + body embedding
  -> identity resolver
  -> persistent person/visit record

In-Store Cameras
  -> person detector
  -> tracker (single-camera)
  -> cross-camera identity association
  -> shelf / product / hand-object reasoning
  -> temporal behavior model
  -> evidence fusion engine
  -> operator queue or real-time alert

Exit Gate
  -> identity confirmation
  -> carried-item verification
  -> POS / transaction reconciliation
  -> suspicious exit scorer

Persistent Store Intelligence Layer
  -> identity graph
  -> visit history
  -> track segments
  -> interactions and incidents
  -> watchlist / blacklist state
  -> retraining dataset curation

Dashboard / APIs
  -> live alerting
  -> person profile
  -> repeat-offender analytics
  -> heatmaps and zone trends
  -> reviewer tools
```

## Recommended Model Stack

### A. Entry And Exit Identity

Use a dual-embedding identity stack:

- face recognition embedding for frontal or near-frontal gate views
- body Re-ID embedding for cases where face is occluded, blurred, or not visible

Recommended production pattern:

- Entry gate face detector: SCRFD or RetinaFace-class detector
- Face embedding model: ArcFace-class recognizer
- Body Re-ID model: TransReID or FastReID-based ViT/OSNet backbone
- Identity resolution: weighted fusion of face score, body score, height proxy, color signature, and entry/exit time priors

Operational rule:

- never rely on face alone
- never rely on body alone at entry or exit when a face is available
- persist both modalities and treat identity as a graph, not a single score

### B. In-Store Multi-Object Tracking

Use a two-layer tracking strategy:

- per-camera tracker: BoT-SORT-ReID or ByteTrack with appearance support
- cross-camera association: gallery search over recent body embeddings, plus zone topology and timestamp priors

Why this is better than the current state:

- current tracker is per-camera only
- cross-camera identity needs appearance memory and camera-transition constraints
- aisle adjacency and store-map priors reduce impossible re-associations

### C. Shoplifting Understanding

Split the task into three model families instead of one monolithic detector:

1. Person and carry-state detection
- person
- hand-bag, backpack, cart, stroller, basket
- carried item state

2. Shelf and item interaction reasoning
- shelf region segmentation
- hand-near-shelf and object-picked transitions
- product disappearance and carry-through tracking

3. Temporal theft classification
- short-window online risk model for real-time alerting
- heavier forensic re-ranker for clip review

Recommended online stack:

- person detector: YOLO11m or RT-DETR-class detector
- tracker: BoT-SORT-ReID
- pose / body cues: lightweight pose or keypoint model only on confirmed tracks
- online temporal model: TCN / compact transformer over 32 to 96 frames

Recommended offline re-score stack:

- VideoMAE V2 or InternVideo2 features over suspicious clips
- binary or multi-head classifier:
  - concealment
  - shelf removal
  - unpaid exit
  - suspicious stash / transfer

### D. Shelf And Product Verification

For high-value shelves and exit lanes, add item-state modeling:

- shelf zones with planogram-aware product anchors
- product segmentation or box detection
- video segmentation for difficult hand-object cases
- exit carry verification against POS basket

Do not try to solve this with only a "shoplifting" person class.

## Production Detection Logic

### Online Risk Scoring

Compute person-level risk from five sources:

- direct concealment or theft-action classifier
- shelf interaction sequence
- bag or concealment context
- unpaid-exit evidence
- historical prior from recent visits

Example fusion:

```text
risk_t =
  0.30 * temporal_theft_prob
  + 0.20 * concealment_prob
  + 0.15 * unpaid_exit_prob
  + 0.15 * item_removal_without_return_prob
  + 0.10 * cross-camera consistency_score
  + 0.10 * prior_visit_risk
```

Alert only when all of these are true:

- track age >= 3 to 5 seconds
- identity confidence >= threshold
- temporal evidence sustained over N frames
- at least two corroborating signals
- no strong negative evidence such as valid POS match or product return

### Exit Validation

At the exit gate, produce a final suspicious-exit score from:

- identity confidence
- carried-item tracks
- shelf-removal events linked to that identity
- POS basket contents and timestamp
- product return events before exit

This stage is mandatory for minimizing false accusations.

## Data Collection And Labeling Plan

### Data Strategy

Create four datasets, not one:

1. Identity dataset
- entry and exit crops
- face crops
- body crops
- cross-camera pairs and triplets

2. Interaction dataset
- hand-to-shelf
- product-picked
- product-returned
- concealment
- basket or cart usage

3. Incident dataset
- confirmed theft
- suspicious but non-theft
- normal shopping edge cases

4. Environment robustness dataset
- glare
- reflections
- crowding
- occlusion
- children beside adults
- uniforms
- winter jackets and loose clothing

### Labeling Policy

Annotate at three levels:

- frame labels for detectors and segmentation
- track-level labels for behavior
- incident-level labels for business outcome

Mandatory hard-negative categories:

- customer holding items before checkout
- customer comparing products
- customer placing item into cart or basket
- parent handling child plus products
- employee restocking shelves
- customers with backpacks or large coats
- customers returning products to shelf after pickup

### Retraining Policy

Replace the current tiny review loop with a governed dataset pipeline:

- human reviewer assigns one of:
  - confirmed theft
  - suspicious but allowed
  - normal shopping
  - ambiguous
- only confirmed theft and high-confidence negatives enter supervised retraining
- ambiguous clips go to a hard-case pool for later review

## Database Design

Use PostgreSQL plus `pgvector` in production.

Persist these entity types:

- identity subject
- embeddings
- visits
- track segments
- track observations
- shelf interactions
- exit assessments
- incidents
- watchlist entries
- alert audit trail

The accompanying SQL draft is in:

- `Documents/21_Retail_Identity_Schema.sql`

## Dashboard Structure

### 1. Individual Profile

Show:

- canonical face/body images
- persistent subject ID
- last seen and first seen
- total visits
- suspicious visits
- confirmed incidents
- current risk score
- camera timeline
- linked evidence clips

### 2. Operations Dashboard

Show:

- active suspicious tracks by store zone
- unresolved review queue
- false-positive rate by camera
- suspicious-zone heatmaps
- alert volume by hour, day, and store
- exit validation mismatch count

### 3. Watchlist Panel

Show:

- watchlist reason
- last seen
- confirmation level
- incident count
- required operator action

Governance rule:

- blacklist only after human-confirmed incidents above policy threshold
- never auto-blacklist on model output alone

## Deployment Blueprint

### Edge Layer

Run on-store:

- frame ingestion
- person detection
- tracking
- lightweight pose or interaction models
- online risk scoring
- short rolling clip buffer

### Regional Or Cloud Layer

Run centrally:

- cross-camera identity graph
- vector search
- heavier clip re-scoring
- historical analytics
- retraining orchestration
- dashboard APIs

### Latency Targets

- person detection + tracking: <= 80 ms per frame at active cameras
- online risk update: <= 150 ms end-to-end
- exit validation: <= 500 ms after gate crossing
- review clip generation: <= 5 s

### Scaling Pattern

- one worker process per 2 to 4 cameras on a mid-range GPU, depending on frame rate
- Kafka or Redis streams for event transport
- PostgreSQL for relational state
- pgvector or FAISS for embedding search
- object storage for clips and crops

## Evaluation And Benchmarking

### Identity Metrics

- same-camera IDF1
- cross-camera IDF1
- HOTA
- Re-ID mAP
- CMC Rank-1 and Rank-5
- visit-link accuracy

### Incident Metrics

- event-level precision and recall
- event-level AUPRC
- false positives per camera-hour
- false positives per 100 visits
- missed-theft rate on adjudicated cases
- unpaid-exit precision

### Operational Metrics

- p50 and p95 latency
- operator review load per day
- percentage of alerts resolved as false positive
- retraining lift on hard-negative benchmark

### Benchmark Sets

Maintain separate held-out sets for:

- daylight vs low light
- crowded vs sparse
- single camera vs cross-camera
- easy theft vs subtle concealment
- regular customers with bags
- checkout-complete but suspicious-looking behavior

## Recommended Rollout Plan

### Phase 1

- replace local-only identity with persistent identity schema
- deploy face/body embedding capture at entry and exit
- switch to cross-camera Re-ID service

### Phase 2

- split online detector from temporal theft classifier
- add product and shelf interaction labels
- add POS reconciliation

### Phase 3

- introduce forensic clip re-scoring
- calibrate per-store thresholds with human-reviewed data
- launch repeat-offender profiling with governance controls

## Immediate Repo Actions

1. Replace the current face embedding implementation with a true recognition model.
2. Move from camera-local identity to persistent global subject IDs.
3. Promote SQLite to PostgreSQL plus `pgvector` for production.
4. Expand the training set far beyond the current `16` reviewed samples.
5. Train separate models for:
   - person and carry state
   - shelf interaction
   - temporal theft confirmation
6. Use POS-aware exit validation before final incident confirmation.
7. Keep a human-in-the-loop for blacklist escalation and retraining labels.
