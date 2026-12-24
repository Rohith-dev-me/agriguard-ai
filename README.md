# AgriGuard — AI Crop Disease Detection, Medicine & Care

**AgriGuard** is a security-first, deep learning web application that helps farmers detect crop leaf diseases from photos, understand leaf symptoms, and get actionable **medicine, organic care, and prevention** instructions — processed **100% in memory with zero user data stored on disk**.

- **Live Web App (Vercel):** https://agriguard-ai-rho.vercel.app/

---

## Team Members
- **Rohith R** (`25CU0310134`)
- **R Lathish Kumar** (`25CU0310139`)
- **S Siva Guru** (`25CU0310136`)

---

## How It Was Developed

1. **Dataset & Preprocessing**
   - Trained on the **PlantVillage** dataset (`54,305` verified color leaf images across **38 crop & disease classes**).
   - Used an **80/20** split with capped balanced class weights (`0.5`–`4.0`) to handle class imbalance (`152` to `5,507` images per class) and field-realistic augmentations (flips, rotations, brightness, contrast).

2. **Model Training (`EfficientNetB0`, `224×224`)**
   - Built a two-phase transfer-learning CNN on Kaggle (`EfficientNetB0` pretrained on ImageNet + `GlobalAveragePooling2D` + `BatchNormalization` + `Dropout` + `Dense(256)` + `Dense(38, softmax)`).
   - Phase 1 trained the classification head (`5` epochs); Phase 2 fine-tuned the top `80` layers (BatchNorm frozen) with `EarlyStopping` and `ReduceLROnPlateau`.
   - **Result:** **99.18% validation accuracy** across all 38 classes ([models/crop_disease_model.keras](models/crop_disease_model.keras)).

3. **Deterministic Disease & Treatment Knowledge Base ([build_disease_kb.py](build_disease_kb.py))**
   - Built [data/disease_info.json](data/disease_info.json) covering all 38 classes with **pathogen type, severity, leaf description, visual symptoms, recommended medicine, organic care, and prevention steps** — avoiding LLM hallucinations on agricultural chemical advice.

4. **Security-Hardened Backend & Eco-Tech Frontend ([app.py](app.py), `static/`)**
   - Built a FastAPI inference server + HTML5/CSS/JS frontend featuring an interactive **pan & zoom Leaf Cropper** so farmers can frame the leaf and remove cluttered backgrounds before scanning.

---

## Technologies Used

| Layer | Technology |
| :--- | :--- |
| **Deep Learning** | TensorFlow `2.22` / Keras (`EfficientNetB0` transfer learning) |
| **Data & Image Processing** | NumPy, Pillow, scikit-learn |
| **Backend API** | FastAPI, Uvicorn (async multipart upload, in-memory inference) |
| **Frontend UI** | Semantic HTML5, CSS3 (warm beige `#f5f0e6` & forest green `#113726`), Vanilla JS + HTML5 Canvas Cropper |
| **Inference & Hosting** | ONNX Runtime (`16.65 MB` model) on **Vercel** (`Fluid Compute`) |
| **Presentation** | [AgriGuard_Presentation.pdf](AgriGuard_Presentation.pdf) & [AgriGuard_Presentation.pptx](AgriGuard_Presentation.pptx) |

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

---

## Deploy 24/7 (Hugging Face Spaces — Free 16 GB RAM)
1. Create a new **Docker** Space on [huggingface.co/spaces](https://huggingface.co/spaces).
2. Connect or push this repository (`Dockerfile` runs non-root `uvicorn` on port `7860`).

