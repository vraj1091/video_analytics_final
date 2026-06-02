Write-Host "Starting Video Analytics System..." -ForegroundColor Green

$root = Get-Location
$env:DETECTION_DEVICE = "cuda"
$env:SHOPLIFTING_DEVICE = "cuda"
$env:SHOPLIFTING_BACKEND_ORDER = "engine,pt,onnx"
$env:EYESPOT_MODEL_BACKEND_ORDER = "engine,pt,onnx"
$env:ENABLE_CAMERA_PROCESSING = "true"
$env:AUTO_START_RTSP = "true"
$env:CAMERA_READ_FPS_LIMIT = "8"
$env:CAMERA_MAX_READ_FAILURES = "15"
$env:CAMERA_MAX_RECONNECT_ATTEMPTS = "30"

# Start Backend
Write-Host "Starting Backend..."
$backendPath = Join-Path $root "video_analytics\backend"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k cd /d `"$backendPath`" && python -m uvicorn app.main:app --reload --reload-dir app --host 0.0.0.0 --port 8000"

# Start Frontend
Write-Host "Starting Frontend..."
$frontendPath = Join-Path $root "video_analytics\frontend"
Start-Process -FilePath "cmd.exe" -ArgumentList "/k cd /d `"$frontendPath`" && npm run dev"

Write-Host "Services started!" -ForegroundColor Green
