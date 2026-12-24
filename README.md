# AgriGuard — AI Crop Disease Detection, Medicine & Care

**AgriGuard** is a security-first, lightweight deep learning web application that helps farmers detect crop leaf diseases from photos, understand leaf symptoms, and get actionable **medicine, organic care, and prevention** instructions — processed **100% in memory with zero user data stored on disk**.

---

## Team Members
- **Rohith R** (`25CU0310134`)
- **R Lathish Kumar** (`25CU0310139`)
- **S Siva Guru** (`25CU0310136`)

---

## How It Was Developed (Step-by-Step)

1. **Dataset Curation & Stratified Splitting ([prepare_splits.py](prepare_splits.py))**
   - Built on the **PlantVillage** dataset (`54,305` verified color leaf images across **38 crop & disease classes**).
   - Verified every image header using Pillow (`Image.verify()`) and created a **70% Train / 15% Validation / 15% Test** stratified split (`38,013` / `8,146` / `8,146` images) with zero data leakage.

2. **Phase 1 — CPU Transfer Learning Baseline ([extract_features.py](extract_features.py), [train_head.py](train_head.py))**
   - Cached `MobileNetV2` (`160×160`) bottleneck features and trained a 38-class dense classifier head with balanced class weights.
   - **Result:** **97.39% held-out test accuracy** (`0.9631` Macro F1, `0.9738` Weighted F1).

3. **Phase 2 — Kaggle GPU/TPU `EfficientNetB0` Upgrade**
   - Trained a deeper `EfficientNetB0` (`224×224`) transfer-learning model on Kaggle with mixed precision, capped balanced class weights, field-realistic augmentations, and top-80-layer fine-tuning.
   - **Result:** **99.18% validation accuracy** across all 38 classes (`models/crop_disease_model.keras`).

4. **Deterministic Disease & Treatment Knowledge Base ([build_disease_kb.py](build_disease_kb.py))**
   - Created `data/disease_info.json` covering all 38 classes with **pathogen type, severity, leaf description, visual symptoms, recommended medicine, organic care, and prevention steps** — avoiding LLM hallucinations on agricultural chemical advice.

5. **Security-Hardened Backend & Eco-Tech Frontend ([app.py](app.py), `static/`)**
   - Built a FastAPI inference server + HTML5/CSS/JS frontend with an interactive **pan & zoom Leaf Cropper** so farmers can frame the leaf and remove cluttered backgrounds before scanning.

---

## Technologies Used

| Layer | Technology |
| :--- | :--- |
| **Deep Learning** | TensorFlow `2.22` / Keras (`EfficientNetB0` & `MobileNetV2` transfer learning) |
| **Data & Metrics** | NumPy, Pillow, scikit-learn (stratified split, class weights, F1/accuracy) |
| **Backend API** | FastAPI, Uvicorn (async multipart upload, in-memory preprocessing) |
| **Frontend UI** | Semantic HTML5, CSS3 (warm beige `#f5f0e6` & forest green `#113726`), Vanilla JS + HTML5 Canvas Cropper |
| **Presentation** | `python-pptx`, `reportlab`, `pymupdf` ([AgriGuard_Presentation.pdf](AgriGuard_Presentation.pdf) / `.pptx`) |

---

## Security Architecture (Defense-in-Depth)
- **Magic-Byte & Decompression-Bomb Guard:** Enforces a `5 MB` hard byte cap, `25M` pixel limit, and Pillow header verification (`JPEG`, `PNG`, `WEBP` only) to block disguised executables.
- **Zero-Disk In-Memory Processing:** Uploads are decoded in RAM via `io.BytesIO`, re-encoded to strip EXIF/GPS metadata, and discarded immediately after prediction (`0 bytes` stored on disk).
- **HTTP & XSS Hardening:** Enforces `Content-Security-Policy` (`script-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Cross-Origin-Resource-Policy: same-origin`, `Sec-Fetch-Site` cross-site isolation on `/predict`, and safe `textContent` DOM rendering (no `innerHTML`).

---

## Run Locally

```bash
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Open **http://127.0.0.1:8000** in your browser.
