# iHub Application Form Answers - EyeSpot Video Analytics

Use these answers for the "Idea Information" step. They are written within the limits shown on the portal screenshots.

## Title of Innovation

EyeSpot: AI CCTV Analytics for Real-Time Retail Security

## Stage of Innovation

Prototype/Minimum Viable Product (MVP)

Note: choose "Proof of Concept (PoC)" only if the portal requires a live customer pilot before selecting MVP. Based on this project repository, MVP is the better stage because a working backend, frontend dashboard, detection modules, model outputs and internal simulations already exist.

## Domain of Innovation

Recommended option: Artificial Intelligence / Machine Learning / Computer Vision / Safety and Security / Retail Tech.

If the dropdown has only broad categories, choose the closest one in this order:
1. Artificial Intelligence / Machine Learning
2. Information Technology / ICT
3. Safety and Security
4. Retail / Enterprise Technology

## Briefly Explain Your Idea

EyeSpot Video Analytics upgrades existing CCTV/IP camera networks into a real-time AI security and operations platform. The system connects to RTSP camera feeds and uses computer vision models, person tracking and behavior rules to detect shoplifting gestures, weapon presence, staff absence, crowding/queue build-up, restricted-zone entry and policy violations. When risk is detected, EyeSpot sends instant alerts with timestamped evidence frames to a web dashboard, so managers and security teams can respond during the incident instead of reviewing footage afterward. The current MVP includes a FastAPI backend, YOLO/ByteTrack-based inference pipeline, React dashboard, alert history, camera management, zone intelligence and internal simulation/detection outputs.

## Elevator Pitch

EyeSpot turns existing CCTV/IP cameras into an AI security assistant that detects shoplifting, weapons, staff absence and crowd risks in real time, sending actionable alerts to a web dashboard without replacing camera hardware.

## How Is The Idea Innovative / USP Of The Idea?

Most CCTV systems are passive; they record incidents but do not understand behavior. EyeSpot's USP is its multi-signal, timeline-based detection pipeline: it combines object/person detection, tracking, pose/body movement, zone rules and sustained evidence before creating an alert. This reduces single-frame false alarms and helps operators focus on verified risk. It works with existing cameras, supports on-prem/edge deployment for privacy, and allows modules to be enabled per camera: shoplifting, weapons, queue density, staff absence, phone/PPE compliance and custom industry detections. The platform is also designed for human review and retraining, making it stronger for each customer environment.

## What Is The Business Model? OR How Will You Generate Revenue?

EyeSpot will operate as a B2B SaaS/PaaS model. Customers can start with a paid pilot/PoC, then move to a monthly per-camera subscription. Suggested pricing: pilot at INR 2,00,000 or equivalent scope-based fee; standard plan at INR 2,000 to INR 3,000 per camera/month; enterprise tier with custom pricing for 100+ cameras, self-hosted/on-prem deployment, API integrations and custom model training. Revenue also comes from setup/integration services, annual maintenance/support, premium modules such as weapon detection, POS integration, cross-camera identity, and analytics reports. Target customers are retail chains, malls, warehouses, factories, schools/campuses, hospitals and government/public safety sites.

## Who Are Your Competitors And How Are You Different From Them?

Competitors include traditional CCTV/VMS vendors such as Hikvision, Dahua, Avigilon, Genetec and BriefCam, AI retail loss-prevention startups such as Lexius.ai, and manual security monitoring services. EyeSpot differs by being software-first and camera-agnostic: customers do not need to replace existing cameras. Unlike basic motion analytics or frame-level object detection, EyeSpot uses temporal behavior intelligence with person tracking, zone context and corroborated evidence. It is broader than retail-only solutions because the same platform supports shoplifting, weapons, PPE/staff compliance, queue analytics and custom detections. It also supports on-prem/edge processing, role-based dashboards and customer-specific model retraining, which is important for privacy, cost and enterprise deployment.

## What Kind Of Support Are You Looking For?

Select:
- B2B
- B2G

Optional:
- B2B2C / Marketplace / Aggregator, only if you plan to sell through security system integrators, CCTV installers, malls, or managed service partners.

Do not select B2C unless you are building a direct consumer/mobile product for individual users.

## Prototype Information / Images

Upload:
- `EyeSpot_Prototype_Summary.png`

Suggested caption if the portal asks:

The uploaded prototype summary shows EyeSpot's MVP flow: existing CCTV/RTSP camera feed, AI inference using YOLO/ByteTrack and behavior rules, real-time alert generation, dashboard review and evidence capture. The current implementation includes backend services, frontend dashboard pages, detection outputs and internal simulation assets.

## Pitch Deck

Upload either:
- `EyeSpot_iHub_Pitch_Deck.pdf`
- `EyeSpot_iHub_Pitch_Deck.pptx`

PDF is usually safest for government/startup portals. Use PPTX only if the portal specifically asks for an editable deck.

## Extra Answers For Later Form Steps

### Problem Statement

Most CCTV systems only record evidence after an incident. Retail stores, malls, warehouses and public facilities cannot manually monitor dozens of feeds continuously, so shoplifting, safety breaches, crowding and security threats are often detected late. EyeSpot solves this by turning existing cameras into real-time AI alert systems.

### Target Customers

Primary customers are retail chains, supermarkets, shopping malls, warehouses, factories, schools/campuses, hospitals, corporate offices and government/public safety departments that already have CCTV infrastructure and need real-time security intelligence.

### Current Status / Traction

The MVP includes a FastAPI backend, React + TypeScript dashboard, camera management, alert history, behavior intelligence pages, YOLO-based detection models, ByteTrack-style person tracking, shoplifting/weapon/compliance modules and saved detection outputs. Internal simulations demonstrate low-latency alerting and the ability to process multiple camera streams.

### Funds / Support Required

Support is required for pilot deployment, GPU/edge infrastructure, dataset expansion, model validation, legal/IP guidance, cybersecurity hardening, product certification, retail/government partner introductions and go-to-market mentoring.

