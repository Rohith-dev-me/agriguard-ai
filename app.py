"""Security-hardened FastAPI backend for Crop Disease Detection & Treatment Guidance."""

from __future__ import annotations

import io
import json
import time
from pathlib import Path

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError

PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_DIR / "models" / "crop_disease_model.keras"
CLASS_NAMES_PATH = PROJECT_DIR / "data" / "class_names.json"
DISEASE_INFO_PATH = PROJECT_DIR / "data" / "disease_info.json"
STATIC_DIR = PROJECT_DIR / "static"
INDEX_HTML_PATH = STATIC_DIR / "index.html"

IMG_SIZE = (224, 224)
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB hard cap
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
Image.MAX_IMAGE_PIXELS = 25_000_000  # Guard against decompression-bomb DoS

class_names: list[str] = json.loads(CLASS_NAMES_PATH.read_text(encoding="utf-8"))
disease_kb: dict[str, dict] = json.loads(DISEASE_INFO_PATH.read_text(encoding="utf-8"))
model: tf.keras.Model = tf.keras.models.load_model(MODEL_PATH)

app = FastAPI(title="AgriGuard Crop Disease Detection", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.middleware("http")
async def security_middleware(request: Request, call_next):
    # Fetch Metadata isolation for non-navigational API endpoints
    if request.url.path == "/predict":
        site = request.headers.get("sec-fetch-site")
        if site == "cross-site":
            return JSONResponse({"detail": "Cross-site requests are forbidden."}, status_code=403)

    response = await call_next(request)
    response.headers["Vary"] = "Sec-Fetch-Dest, Sec-Fetch-Mode, Sec-Fetch-Site"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), geolocation=(), microphone=()"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin-allow-popups"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' blob: data:; "
        "object-src 'none'; "
        "base-uri 'none'; "
        "frame-ancestors 'none';"
    )
    return response


def validate_and_preprocess(raw_bytes: bytes) -> np.ndarray:
    """Verify image magic bytes in-memory (zero disk writes), strip EXIF, and preprocess."""
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 5 MB).")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            if img.format not in ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported image format. Allowed: JPEG, PNG, WEBP.",
                )
            img.verify()

        # Re-open after verify() to decode pixels cleanly (strips EXIF/GPS metadata)
        with Image.open(io.BytesIO(raw_bytes)) as img:
            rgb = img.convert("RGB").resize(IMG_SIZE, Image.Resampling.BILINEAR)
            arr = np.asarray(rgb, dtype=np.float32)
    except HTTPException:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError):
        raise HTTPException(status_code=400, detail="Invalid or corrupted image file.")

    # EfficientNetB0 expects [0, 255] float32 RGB inputs directly (built-in Rescaling)
    return np.expand_dims(arr, axis=0)


@app.get("/", response_class=HTMLResponse)
async def home() -> HTMLResponse:
    return HTMLResponse(INDEX_HTML_PATH.read_text(encoding="utf-8"))


@app.get("/health")
async def health() -> JSONResponse:
    return JSONResponse({"status": "ok", "num_classes": len(class_names)})


@app.post("/predict")
async def predict(file: UploadFile = File(...)) -> JSONResponse:
    raw_bytes = await file.read(MAX_UPLOAD_BYTES + 1)
    batch = validate_and_preprocess(raw_bytes)

    t0 = time.perf_counter()
    probs = model.predict(batch, verbose=0)[0]
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    top_indices = np.argsort(probs)[::-1][:3]
    top_idx = int(top_indices[0])
    top_raw = class_names[top_idx]
    top_info = disease_kb.get(top_raw, {})

    predictions = []
    for idx in top_indices:
        raw_lbl = class_names[int(idx)]
        info = disease_kb.get(raw_lbl, {})
        predictions.append(
            {
                "raw_label": raw_lbl,
                "crop": info.get("crop", raw_lbl),
                "condition": info.get("condition", "Unknown"),
                "confidence": round(float(probs[int(idx)]) * 100.0, 2),
            }
        )

    return JSONResponse(
        {
            "inference_ms": round(elapsed_ms, 1),
            "diagnosis": {
                **top_info,
                "raw_label": top_raw,
                "confidence": round(float(probs[top_idx]) * 100.0, 2),
            },
            "predictions": predictions,
        }
    )
