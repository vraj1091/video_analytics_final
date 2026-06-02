# EyeSpot 30-Camera GPU Deployment

Target: one rental GPU server with **16 GB VRAM**.

This profile is designed for up to 30 RTSP cameras by using:

- CUDA PyTorch + TensorRT
- `.engine` model priority before `.onnx` / `.pt`
- 1 FPS analytics grab per camera
- stale-frame dropping
- throttled secondary models
- capped RTSP decode FPS to reduce CPU pressure

## Minimum Rental Server

- GPU: NVIDIA 16 GB VRAM, for example T4 16 GB, A4000 16 GB, RTX 4080 16 GB, RTX 4060 Ti 16 GB
- CPU: 12-16 vCPU minimum
- RAM: 32 GB minimum
- Disk: 150-250 GB NVMe SSD
- Network: 1 Gbps
- OS: Ubuntu 22.04/24.04

## Host Prerequisites

Install NVIDIA driver, Docker, Docker Compose, and NVIDIA Container Toolkit.

Verify GPU access:

```bash
nvidia-smi
docker run --rm --gpus all nvidia/cuda:12.1.1-base-ubuntu22.04 nvidia-smi
```

## Configure

```bash
cd video_analytics
cp production.gpu30.env.example .env.gpu30
nano .env.gpu30
```

Set at least:

- `POSTGRES_PASSWORD`
- `SECRET_KEY`
- `CORS_ORIGINS`

Place your custom shoplifting model as:

```text
backend/best.pt
```

or set:

```env
SHOPLIFTING_MODEL=/app/best.pt
```

## Build TensorRT Engines

Build the GPU image and compile engines on the same GPU machine:

```bash
docker compose --profile tools -f docker-compose.gpu30.yml --env-file .env.gpu30 build engine-builder
docker compose --profile tools -f docker-compose.gpu30.yml --env-file .env.gpu30 run --rm engine-builder
docker compose -f docker-compose.gpu30.yml --env-file .env.gpu30 build backend
```

This creates `.engine` files next to models in `backend/`, for example:

```text
backend/yolov8n.engine
backend/yolov8n-pose.engine
backend/best.engine
```

TensorRT engines are GPU-specific. Rebuild them if you change rental GPU type.

## Run Production Stack

```bash
docker compose -f docker-compose.gpu30.yml --env-file .env.gpu30 up -d --build
```

Check logs:

```bash
docker compose -f docker-compose.gpu30.yml logs -f backend
```

You should see CUDA/TensorRT model loading and detection worker stats like:

```text
grab=1.0 FPS
infer_width=640px
global_inference_lock=enabled
max_queue=90
```

## 30-Camera Runtime Defaults

Use these first:

```env
EYESPOT_GRAB_FPS=1
EYESPOT_INFER_WIDTH=640
EYESPOT_MAX_QUEUE_DEPTH=90
EYESPOT_MAX_FRAME_AGE_SECONDS=3.5
EYESPOT_INFERENCE_WORKERS=2
EYESPOT_SERIALIZE_INFERENCE=true
EYESPOT_SECONDARY_INTERVAL_S=2
EYESPOT_POSE_INTERVAL_S=6
EYESPOT_MAX_SECONDARY_PER_FRAME=1
CAMERA_READ_FPS_LIMIT=6
MAX_CONCURRENT_RTSP=6
```

After a clean 12-24 hour soak test, you can try:

```env
EYESPOT_SERIALIZE_INFERENCE=false
EYESPOT_INFERENCE_WORKERS=3
```

Only keep that if VRAM stays stable and logs show no TensorRT/Ultralytics thread errors.

## Camera Feature Rules

For 30 cameras on one 16 GB GPU:

- Good: person, zone, queue, crowd, one main business model like shoplifting
- OK if throttled: weapon, PPE, mask
- Expensive: criminal/watchlist, face identity, pose-heavy phone detection

Do not enable every detector on every camera. Use per-camera toggles and reserve heavy detections for important zones.

## Expected Throughput

Realistic target on 16 GB VRAM:

- 30 cameras at 1 FPS analytics each
- RTSP decode capped around 6 FPS per camera
- TensorRT `.engine` models loaded
- secondary detections throttled to every 2-8 seconds

For 30 cameras at 5-10 FPS analytics each, use more GPU or split cameras across workers/servers.
