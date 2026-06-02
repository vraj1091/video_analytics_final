"""Compile EyeSpot YOLO models to TensorRT engines for GPU deployment.

Run this on the same NVIDIA GPU machine that will serve production traffic.
TensorRT engines are hardware-specific.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path
from typing import Iterable, Optional

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"


def _existing(paths: Iterable[Path]) -> list[Path]:
    seen: set[str] = set()
    found: list[Path] = []
    for path in paths:
        resolved = path.resolve()
        key = str(resolved)
        if key in seen or not resolved.exists():
            continue
        seen.add(key)
        found.append(resolved)
    return found


def _model_candidates() -> list[Path]:
    configured_shoplifting = os.getenv("SHOPLIFTING_MODEL")
    candidates = [
        BACKEND / "yolov8n.pt",
        BACKEND / "yolov8n-pose.pt",
        BACKEND / "best.pt",
        ROOT / "detect" / "shoplifting_allclasses" / "weights" / "best.pt",
        ROOT / "detect" / "shoplifting_allclasses" / "weights" / "best.onnx",
        ROOT / "detect" / "stable_150epochs" / "weights" / "best.pt",
        ROOT / "detect" / "stable_150epochs" / "weights" / "last.pt",
    ]
    if configured_shoplifting:
        configured = Path(configured_shoplifting)
        candidates.insert(0, configured if configured.is_absolute() else (ROOT / configured))

    # Also compile ONNX fallbacks next to the base models if they already exist.
    candidates.extend([
        BACKEND / "yolov8n.onnx",
        BACKEND / "yolov8n-pose.onnx",
    ])
    return _existing(candidates)


def _engine_path(source: Path) -> Path:
    return source.with_suffix(".engine")


def _compile_with_trtexec(source: Path, workspace_mb: int, fp16: bool) -> Optional[Path]:
    trtexec = shutil.which("trtexec")
    if not trtexec:
        return None
    engine = _engine_path(source)
    cmd = [
        trtexec,
        f"--onnx={source}",
        f"--saveEngine={engine}",
        f"--memPoolSize=workspace:{workspace_mb}",
    ]
    if fp16:
        cmd.append("--fp16")
    subprocess.run(cmd, check=True)
    return engine


def _compile_with_ultralytics(source: Path, workspace_gb: int, fp16: bool, imgsz: int) -> Path:
    task = "pose" if "pose" in source.stem.lower() else "detect"
    model = YOLO(str(source), task=task)
    exported = model.export(
        format="engine",
        device=0,
        half=fp16,
        workspace=workspace_gb,
        imgsz=imgsz,
    )
    return Path(exported).resolve()


def compile_model(source: Path, workspace_gb: int, fp16: bool, imgsz: int, force: bool) -> None:
    engine = _engine_path(source)
    if engine.exists() and not force:
        print(f"[skip] {engine} already exists")
        return

    print(f"[compile] {source}")
    if source.suffix.lower() == ".onnx":
        built = _compile_with_trtexec(source, workspace_gb * 1024, fp16)
        if built is None:
            print("[warn] trtexec not found; trying Ultralytics ONNX->engine export")
            built = _compile_with_ultralytics(source, workspace_gb, fp16, imgsz)
    else:
        built = _compile_with_ultralytics(source, workspace_gb, fp16, imgsz)
    print(f"[ok] {built}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile EyeSpot models to TensorRT .engine files")
    parser.add_argument("--workspace", type=int, default=8, help="TensorRT builder workspace in GB")
    parser.add_argument("--imgsz", type=int, default=640, help="Export image size")
    parser.add_argument("--fp32", action="store_true", help="Disable FP16 export")
    parser.add_argument("--force", action="store_true", help="Rebuild engines even if they exist")
    args = parser.parse_args()

    models = _model_candidates()
    if not models:
        raise SystemExit("No model files found to compile.")

    print("Compiling TensorRT engines on this GPU. Do not move engines to a different GPU type.")
    for model_path in models:
        compile_model(model_path, args.workspace, not args.fp32, args.imgsz, args.force)


if __name__ == "__main__":
    main()
