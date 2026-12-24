"""Generate 16:9 widescreen PDF and PPTX presentations for AgriGuard."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

PROJECT_DIR = Path(__file__).resolve().parent
PDF_OUT = PROJECT_DIR / "AgriGuard_Presentation.pdf"
PPTX_OUT = PROJECT_DIR / "AgriGuard_Presentation.pptx"
HERO_IMG = PROJECT_DIR / "static" / "hero-crops.jpg"
TECH_IMG = PROJECT_DIR / "static" / "tech-crops.jpg"

# Brand Palette
FOREST = "#113726"
FOREST_DARK = "#0B261A"
EMERALD = "#1DB954"
BEIGE = "#F5F0E6"
BEIGE_CARD = "#FBF8F2"
INK = "#111827"
SLATE = "#4B5563"
LINE = "#DFD7C7"
WHITE = "#FFFFFF"

TEAM = [
    ("Rohith R", "25CU0310134"),
    ("R Lathish Kumar", "25CU0310139"),
    ("S Siva Guru", "25CU0310136"),
]

PAPERS_2025_2026 = [
    (
        "Anand Kumar et al. (arXiv, Aug 2025)",
        "Mobile-Friendly Deep Learning for Plant Disease Detection: A Lightweight CNN Benchmark Across 101 Classes of 33 Crops",
        "Benchmarked MobileNetV2, MobileNetV3 & EfficientNet across PlantVillage, PlantDoc & PlantWild for mobile devices.",
    ),
    (
        "Dayananda Sagar Univ. (ITM Web Conf., 2025)",
        "Plant Leaf Disease Detection using MobileNetV2",
        "Evaluated MobileNetV2 transfer learning on PlantVillage (54,305 images, 38 classes), achieving 94.32% validation accuracy.",
    ),
    (
        "Hunan Agric. Univ. (Frontiers, Aug 2025)",
        "LiSA-MobileNetV2: Swish Activation & Attention for Rice Disease Classification",
        "Enhanced MobileNetV2 with restructured inverted residuals and SE attention (95.68% accuracy, lower FLOPs).",
    ),
    (
        "JISEM (2025)",
        "Hybrid MobileNetV2-Compact CNN Architecture with LIME Integration",
        "Combined MobileNetV2 with compact CNNs and LIME Explainable AI (~95% accuracy) for transparent field diagnostics.",
    ),
    (
        "arXiv Preprint (Dec 2025)",
        "Interpretable Plant Leaf Disease Detection Using Attention-Enhanced CNN",
        "CBAM-VGG16 with Grad-CAM, Grad-CAM++ & LRP explainability, achieving up to 98.87% accuracy across datasets.",
    ),
    (
        "IEEE IEMECON (Early 2026)",
        "A Deep Learning-Based Approach for Plant Disease Detection",
        "Fine-tuned ResNet-50 for early-stage automated plant disease identification, reaching 99.54% evaluation accuracy.",
    ),
    (
        "Cross-Domain Benchmark (2026)",
        "Deployable Deep Learning via Ensemble Learning, Knowledge Distillation & Quantization",
        "Addressed lab-to-field domain shift via ensemble distillation to ShuffleNetV2 + INT8 quantization (99.15% ensemble).",
    ),
]


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ---------------------------------------------------------------------------
# 1. PDF GENERATION (16:9 Widescreen: 960 x 540 pt)
# ---------------------------------------------------------------------------
W, H = 960, 540


def rl_y(top_y: float) -> float:
    """Convert top-down y coordinate to ReportLab bottom-up y."""
    return H - top_y


def draw_wrapped(
    c: canvas.Canvas,
    text: str,
    x: float,
    top_y: float,
    max_w: float,
    font: str = "Helvetica",
    size: float = 11,
    leading: float = 15,
    color_hex: str = SLATE,
) -> float:
    c.setFont(font, size)
    c.setFillColor(colors.HexColor(color_hex))
    lines = simpleSplit(text, font, size, max_w)
    y = top_y
    for line in lines:
        c.drawString(x, rl_y(y), line)
        y += leading
    return y


def draw_card(
    c: canvas.Canvas,
    x: float,
    top_y: float,
    w: float,
    h: float,
    fill_hex: str = BEIGE_CARD,
    stroke_hex: str = LINE,
    radius: float = 10,
) -> None:
    c.setFillColor(colors.HexColor(fill_hex))
    c.setStrokeColor(colors.HexColor(stroke_hex))
    c.setLineWidth(1)
    c.roundRect(x, rl_y(top_y + h), w, h, radius, stroke=1, fill=1)


def draw_header_footer(c: canvas.Canvas, page_num: int, total_pages: int, section_tag: str) -> None:
    # Beige background
    c.setFillColor(colors.HexColor(BEIGE))
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # Top accent bar
    c.setFillColor(colors.HexColor(FOREST))
    c.rect(0, rl_y(6), W, 6, stroke=0, fill=1)

    # Section tag
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(colors.HexColor(EMERALD))
    c.drawString(48, rl_y(34), section_tag.upper())

    # Footer line & slide number
    c.setStrokeColor(colors.HexColor(LINE))
    c.setLineWidth(0.8)
    c.line(48, rl_y(506), W - 48, rl_y(506))

    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.HexColor(SLATE))
    c.drawString(48, rl_y(522), "AgriGuard  |  AI Crop Disease Detection & Care")
    c.drawRightString(W - 48, rl_y(522), f"{page_num} / {total_pages}")


def build_pdf() -> None:
    c = canvas.Canvas(str(PDF_OUT), pagesize=(W, H))
    c.setTitle("AgriGuard - AI Crop Disease Detection & Care")
    total = 9

    # --- SLIDE 1: Title & Team ---
    c.setFillColor(colors.HexColor(FOREST_DARK))
    c.rect(0, 0, W, H, stroke=0, fill=1)
    if HERO_IMG.exists():
        c.saveState()
        c.setFillAlpha(0.24)
        c.drawImage(str(HERO_IMG), 0, 0, width=W, height=H, preserveAspectRatio=True, anchor="c")
        c.restoreState()

    # Pill badge
    c.setFillColor(colors.HexColor(EMERALD))
    c.roundRect(56, rl_y(96), 235, 24, 12, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 9.5)
    c.setFillColor(colors.HexColor(FOREST_DARK))
    c.drawString(70, rl_y(88), "LIGHTWEIGHT CNN  •  SECURITY-FIRST AI")

    c.setFont("Helvetica-Bold", 38)
    c.setFillColor(colors.HexColor(WHITE))
    c.drawString(56, rl_y(160), "AgriGuard")
    c.setFont("Helvetica-Bold", 24)
    c.drawString(56, rl_y(196), "AI Crop Disease Detection, Medicine & Care")

    draw_wrapped(
        c,
        "Converting unstructured leaf photos into verified 38-class diagnoses, treatment plans, and organic care — processed 100% in memory with zero-disk privacy.",
        56,
        235,
        580,
        size=13,
        leading=18,
        color_hex="#D1FAE5",
    )

    # Team Member Cards
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(colors.HexColor("#A7F3D0"))
    c.drawString(56, rl_y(352), "PROJECT TEAM")

    card_w = 262
    for idx, (name, reg) in enumerate(TEAM):
        cx = 56 + idx * (card_w + 20)
        c.setFillColor(colors.HexColor("#16432F"))
        c.setStrokeColor(colors.HexColor("#2A684B"))
        c.roundRect(cx, rl_y(448), card_w, 78, 10, stroke=1, fill=1)
        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(colors.HexColor(WHITE))
        c.drawString(cx + 18, rl_y(398), name)
        c.setFont("Helvetica", 11)
        c.setFillColor(colors.HexColor("#A7F3D0"))
        c.drawString(cx + 18, rl_y(422), f"Reg No: {reg}")

    c.showPage()

    # --- SLIDE 2: Problem Statement & Solution ---
    draw_header_footer(c, 2, total, "01 / Problem & Solution")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "Why Farmers Need Fast, Reliable Leaf Diagnostics")

    # Left Card: Problem
    draw_card(c, 48, 98, 415, 375)
    c.setFont("Helvetica-Bold", 15)
    c.setFillColor(colors.HexColor("#B91C1C"))
    c.drawString(70, rl_y(130), "The Problem")
    problems = [
        ("Late Disease Detection", "Fungal, bacterial, and viral blights spread rapidly before expert agronomists can visit the field."),
        ("Hardware Constraints", "Farmers use budget phones/laptops without GPUs; heavy cloud models are slow or costly."),
        ("Unstructured Field Data", "Raw leaf photos vary in lighting, framing, and background clutter."),
        ("Data & Upload Security Risks", "Unvalidated file uploads risk malware, XSS, decompression bombs, and GPS/EXIF leaks."),
    ]
    py = 164
    for title, desc in problems:
        c.setFont("Helvetica-Bold", 11.5)
        c.setFillColor(colors.HexColor(INK))
        c.drawString(70, rl_y(py), f"• {title}")
        py = draw_wrapped(c, desc, 82, py + 16, 360, size=10, leading=14) + 12

    # Right Card: Solution
    draw_card(c, 492, 98, 420, 375, fill_hex=WHITE)
    c.setFont("Helvetica-Bold", 15)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(514, rl_y(130), "Our Solution: AgriGuard")
    solutions = [
        ("Lightweight CNN (MobileNetV2)", "97.39% held-out test accuracy across 38 crop/disease classes on standard CPU hardware."),
        ("Actionable Medicine & Care", "Maps predictions to a deterministic 38-class Knowledge Base (medicine, organic care, prevention)."),
        ("Interactive Leaf Framing", "Built-in pan & zoom cropper lets farmers isolate the leaf from messy farm backgrounds."),
        ("Zero-Storage Security", "In-memory validation, EXIF stripping, magic-byte checks, CSP, and Fetch Metadata isolation."),
    ]
    py = 164
    for title, desc in solutions:
        c.setFont("Helvetica-Bold", 11.5)
        c.setFillColor(colors.HexColor(FOREST))
        c.drawString(514, rl_y(py), f"• {title}")
        py = draw_wrapped(c, desc, 526, py + 16, 366, size=10, leading=14) + 12

    c.showPage()

    # --- SLIDE 3: Dataset & Data Pipeline ---
    draw_header_footer(c, 3, total, "02 / Dataset & Data Pipeline")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "PlantVillage Dataset & Unstructured-to-Structured Flow")

    stats = [
        ("54,305", "Verified Color Images"),
        ("38", "Crop & Disease Classes"),
        ("70 / 15 / 15", "Stratified Train / Val / Test"),
        ("0", "Corrupt Images Found"),
    ]
    for i, (num, lbl) in enumerate(stats):
        sx = 48 + i * 220
        draw_card(c, sx, 102, 204, 92, fill_hex=WHITE)
        c.setFont("Helvetica-Bold", 24)
        c.setFillColor(colors.HexColor(FOREST))
        c.drawString(sx + 18, rl_y(142), num)
        c.setFont("Helvetica", 10)
        c.setFillColor(colors.HexColor(SLATE))
        c.drawString(sx + 18, rl_y(168), lbl)

    draw_card(c, 48, 214, 864, 130)
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(70, rl_y(242), "Data Type Transformation: Unstructured Input  ->  Structured Output")
    steps = [
        ("1. Unstructured Input", "Raw JPEG/PNG/WEBP leaf pixels (160x160 RGB) uploaded by farmer."),
        ("2. CNN Feature Extraction", "Frozen MobileNetV2 backbone extracts 1,280-dim leaf & lesion features."),
        ("3. Structured JSON Output", "Fixed schema: crop, condition, confidence, symptoms, medicine, care, prevention."),
    ]
    for i, (st, sd) in enumerate(steps):
        bx = 70 + i * 280
        draw_card(c, bx, 258, 258, 70, fill_hex=WHITE)
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(colors.HexColor(INK))
        c.drawString(bx + 12, rl_y(278), st)
        draw_wrapped(c, sd, bx + 12, 294, 234, size=9.5, leading=12.5)

    draw_card(c, 48, 362, 864, 112, fill_hex=WHITE)
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(70, rl_y(388), "Split Integrity & Class Imbalance Handling")
    draw_wrapped(
        c,
        "• Stratified splits: 38,013 Train | 8,146 Validation | 8,146 Held-out Test (seed=42) — zero data leakage.\n"
        "• Class range: 152 images (Potato___healthy) up to 5,507 images (Orange___Huanglongbing) handled via balanced class weights.",
        70,
        412,
        820,
        size=10.5,
        leading=16,
    )
    c.showPage()

    # --- SLIDE 4: Model Architecture ---
    draw_header_footer(c, 4, total, "03 / Model Architecture")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "Why Lightweight CNN Transfer Learning (MobileNetV2)")

    draw_card(c, 48, 102, 510, 370, fill_hex=WHITE)
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(70, rl_y(132), "Two-Stage Transfer Learning Pipeline")
    arch_items = [
        ("Input Layer", "160 x 160 x 3 RGB image normalized via MobileNetV2 preprocess_input."),
        ("Pretrained Backbone", "MobileNetV2 (ImageNet weights, depthwise separable convolutions, global avg pooling -> 1,280 features)."),
        ("Custom Classifier Head", "BatchNorm -> Dropout(0.3) -> Dense(256, ReLU) -> Dropout(0.3) -> Dense(38, Softmax)."),
        ("Training Strategy", "Cached 1,280-dim bottleneck features once; trained head for 30 epochs with Adam (1e-3 -> 6.25e-5) & EarlyStopping."),
    ]
    ay = 164
    for title, desc in arch_items:
        c.setFont("Helvetica-Bold", 11.5)
        c.setFillColor(colors.HexColor(INK))
        c.drawString(70, rl_y(ay), title)
        ay = draw_wrapped(c, desc, 70, ay + 15, 465, size=10, leading=14) + 14

    draw_card(c, 578, 102, 334, 370, fill_hex=FOREST)
    c.setFont("Helvetica-Bold", 15)
    c.setFillColor(colors.HexColor(WHITE))
    c.drawString(600, rl_y(134), "Why Lightweight CNN?")
    reasons = [
        "Runs fast on standard CPU (no GPU required for farmers or clinics).",
        "Compact ~3.4M parameter footprint (~14 MB) vs heavy VGG16 (138M) or ResNet50 (25M).",
        "Lower overfitting risk on smaller classes (e.g., 152-image classes).",
        "Low-latency web inference suitable for real-time mobile & desktop use.",
    ]
    ry = 172
    for r in reasons:
        ry = draw_wrapped(c, f"✓  {r}", 600, ry, 290, size=10.5, leading=15, color_hex="#D1FAE5") + 14

    c.showPage()

    # --- SLIDE 5: Evaluation & Iterative Retraining ---
    draw_header_footer(c, 5, total, "04 / Evaluation & Iterative Testing")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "Held-Out Test Results & Real-World Generalization")

    metrics = [
        ("97.39%", "Baseline Test Accuracy (8,146 imgs)"),
        ("0.9631", "Baseline Macro F1 Score"),
        ("0.9738", "Baseline Weighted F1 Score"),
        ("97.04%", "Best Validation Accuracy (Epoch 30)"),
    ]
    for i, (val, lbl) in enumerate(metrics):
        mx = 48 + i * 220
        draw_card(c, mx, 102, 204, 88, fill_hex=WHITE)
        c.setFont("Helvetica-Bold", 24)
        c.setFillColor(colors.HexColor(EMERALD if i == 0 else FOREST))
        c.drawString(mx + 16, rl_y(140), val)
        c.setFont("Helvetica", 9.5)
        c.setFillColor(colors.HexColor(SLATE))
        c.drawString(mx + 16, rl_y(165), lbl)

    draw_card(c, 48, 208, 420, 265)
    c.setFont("Helvetica-Bold", 13.5)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(70, rl_y(236), "Lowest 5 Classes (Baseline Test F1)")
    low5 = [
        ("Corn Gray Leaf Spot (n=77)", "0.8250"),
        ("Potato Healthy (n=23)", "0.8293"),
        ("Tomato Early Blight (n=150)", "0.8385"),
        ("Corn Northern Leaf Blight (n=147)", "0.9028"),
        ("Tomato Target Spot (n=211)", "0.9082"),
    ]
    ly = 266
    for cname, cf1 in low5:
        c.setFont("Helvetica", 10.5)
        c.setFillColor(colors.HexColor(INK))
        c.drawString(70, rl_y(ly), cname)
        c.setFont("Helvetica-Bold", 10.5)
        c.setFillColor(colors.HexColor(FOREST))
        c.drawRightString(446, rl_y(ly), f"F1 = {cf1}")
        ly += 34

    draw_card(c, 488, 208, 424, 265, fill_hex=WHITE)
    c.setFont("Helvetica-Bold", 13.5)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(510, rl_y(236), "Iterative Retraining & Field Testing")
    draw_wrapped(
        c,
        "• Synthetic Natural-BG Fine-Tune (4 epochs): 84.14% clean test, 77.53% synthetic outdoor-BG test.\n"
        "• Class-Balanced Potato + BG Fine-Tune (4 epochs): 94.62% overall test accuracy (0.9238 Macro F1).\n"
        "• PlantDoc Field Test: Real-world foliage backgrounds degrade studio-trained models.\n"
        "• Product Fix: Kept the 97.39% model and built an interactive pan/zoom Leaf Cropper in the UI so farmers frame the leaf cleanly.",
        510,
        266,
        380,
        size=10.2,
        leading=15,
    )
    c.showPage()

    # --- SLIDE 6: Security-First Architecture ---
    draw_header_footer(c, 6, total, "05 / Security Architecture")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "Defense-in-Depth Security for Farmer & App Data")

    sec_cards = [
        ("01  Magic-Byte & Decompression Guard",
         "• Hard 5 MB upload cap (+1 byte stream check, never trusts Content-Length).\n• 25M-pixel limit blocks PNG decompression-bomb DoS.\n• Pillow img.verify() restricts to real JPEG, PNG, and WEBP headers."),
        ("02  Zero-Disk In-Memory Processing",
         "• Uploaded images are decoded in RAM via io.BytesIO and never written to disk.\n• Re-encoding pixels strips all EXIF & GPS location metadata.\n• Eliminates path traversal, stored malware, and user photo retention."),
        ("03  CSP, Fetch Metadata & XSS Defense",
         "• Strict Content-Security-Policy (script-src 'self', object-src 'none', frame-ancestors 'none').\n• X-Frame-Options: DENY, X-Content-Type-Options: nosniff, CORP: same-origin.\n• Rejects cross-site POST /predict via Sec-Fetch-Site; DOM uses textContent (no innerHTML)."),
        ("04  Deterministic Medicine Knowledge Base",
         "• Predictions map to a curated 38-class JSON Knowledge Base (disease_info.json).\n• Zero generative AI hallucination risk on chemical/fungicide dosage or care.\n• Disabled Swagger/ReDoc endpoints (docs_url=None) in server config."),
    ]
    for i, (stitle, sbody) in enumerate(sec_cards):
        col = i % 2
        row = i // 2
        cx = 48 + col * 442
        cy = 104 + row * 190
        draw_card(c, cx, cy, 422, 172, fill_hex=WHITE)
        c.setFont("Helvetica-Bold", 13)
        c.setFillColor(colors.HexColor(FOREST))
        c.drawString(cx + 18, rl_y(cy + 28), stitle)
        draw_wrapped(c, sbody, cx + 18, cy + 54, 386, size=10, leading=15)

    c.showPage()

    # --- SLIDE 7: Web Application Features ---
    draw_header_footer(c, 7, total, "06 / Web Application Features")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "AgriGuard Web Platform: Leaf Analyzer, Medicine & Care")

    draw_card(c, 48, 104, 422, 368, fill_hex=WHITE)
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(70, rl_y(134), "1. Upload & Frame Leaf (Frontend)")
    fe_items = [
        "Click or Drag-and-Drop upload (JPEG, PNG, WEBP up to 5 MB).",
        "Interactive HTML5 Canvas Cropper: drag to center the leaf and zoom slider (1x–3x) to remove background clutter.",
        "Geneex-inspired eco-tech UI: deep forest green (#113726), emerald (#1DB954), warm beige (#F5F0E6), scroll reveal animations.",
    ]
    fy = 166
    for item in fe_items:
        fy = draw_wrapped(c, f"• {item}", 70, fy, 378, size=10.5, leading=15) + 12

    draw_card(c, 490, 104, 422, 368, fill_hex=WHITE)
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(512, rl_y(134), "2. Diagnosis, Medicine & Care Output")
    be_items = [
        "Crop, pathogen type, severity badge, and Top-3 confidence bars.",
        "Detailed Leaf & Condition Description + Visual Symptoms.",
        "Recommended Medicine (targeted fungicides/bactericides/miticides).",
        "Organic & Field Care (neem oil, copper soap, pruning, airflow).",
        "Prevention & Spread Control guidelines for neighboring crops.",
    ]
    by = 166
    for item in be_items:
        by = draw_wrapped(c, f"• {item}", 512, by, 378, size=10.5, leading=15) + 10

    c.showPage()

    # --- SLIDE 8: 2025-2026 Research Papers ---
    draw_header_footer(c, 8, total, "07 / Literature Review (2025 - 2026)")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "Recent Research Papers (2025–2026)")

    ry = 96
    for idx, (venue, title, summary) in enumerate(PAPERS_2025_2026):
        draw_card(c, 48, ry, 864, 52, fill_hex=WHITE if idx % 2 == 0 else BEIGE_CARD, radius=7)
        c.setFont("Helvetica-Bold", 9.5)
        c.setFillColor(colors.HexColor(FOREST))
        c.drawString(62, rl_y(ry + 16), f"[{idx + 1}] {venue} — {title}")
        c.setFont("Helvetica", 9)
        c.setFillColor(colors.HexColor(SLATE))
        c.drawString(62, rl_y(ry + 36), summary)
        ry += 58

    c.showPage()

    # --- SLIDE 9: Conclusion & Future Scope ---
    draw_header_footer(c, 9, total, "08 / Conclusion & Future Scope")
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(colors.HexColor(INK))
    c.drawString(48, rl_y(70), "Conclusion & Future Roadmap")

    draw_card(c, 48, 104, 422, 300, fill_hex=FOREST)
    c.setFont("Helvetica-Bold", 15)
    c.setFillColor(colors.HexColor(WHITE))
    c.drawString(70, rl_y(136), "Key Takeaways")
    conclusions = [
        "Achieved 97.39% test accuracy (0.9631 Macro F1) across 38 PlantVillage classes using lightweight MobileNetV2.",
        "Delivered a complete farmer workflow: photo framing -> diagnosis -> medicine & organic care.",
        "Hardened against real-world web & upload threats with zero-disk in-memory processing and strict CSP.",
    ]
    cy = 172
    for item in conclusions:
        cy = draw_wrapped(c, f"✓  {item}", 70, cy, 378, size=10.8, leading=16, color_hex="#D1FAE5") + 14

    draw_card(c, 490, 104, 422, 300, fill_hex=WHITE)
    c.setFont("Helvetica-Bold", 15)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawString(512, rl_y(136), "Future Scope")
    future = [
        "Integrate multi-domain field datasets (e.g., PlantDoc) with knowledge distillation & INT8 quantization.",
        "Add Grad-CAM visual heatmaps to highlight exact diseased leaf regions.",
        "Support multilingual regional farmer interfaces & offline PWA/TFLite mobile deployment.",
    ]
    fy = 172
    for item in future:
        fy = draw_wrapped(c, f"->  {item}", 512, fy, 378, size=10.8, leading=16) + 14

    # Bottom team banner
    draw_card(c, 48, 420, 864, 56, fill_hex=BEIGE_CARD)
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.HexColor(FOREST))
    c.drawCentredString(
        W / 2,
        rl_y(452),
        "Team: Rohith R (25CU0310134)   •   R Lathish Kumar (25CU0310139)   •   S Siva Guru (25CU0310136)",
    )

    c.showPage()
    c.save()
    print(f"Saved PDF -> {PDF_OUT}")


# ---------------------------------------------------------------------------
# 2. PPTX GENERATION (16:9 Widescreen: 13.333 x 7.5 in)
# ---------------------------------------------------------------------------
def set_slide_bg(slide, hex_color: str) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(hex_color)


def add_box(slide, x, y, w, h, fill_hex: str, border_hex: str | None = None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = hex_to_rgb(fill_hex)
    if border_hex:
        shape.line.color.rgb = hex_to_rgb(border_hex)
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text(
    slide,
    x,
    y,
    w,
    h,
    text: str,
    size: int = 12,
    bold: bool = False,
    color_hex: str = INK,
    align=PP_ALIGN.LEFT,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.name = "Calibri"
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = hex_to_rgb(color_hex)
    return tb


def ppt_header(slide, tag: str, title: str, num: int, total: int = 9) -> None:
    set_slide_bg(slide, BEIGE)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = hex_to_rgb(FOREST)
    bar.line.fill.background()

    add_text(slide, 0.65, 0.25, 6, 0.3, tag.upper(), size=10, bold=True, color_hex=EMERALD)
    add_text(slide, 0.65, 0.55, 12, 0.55, title, size=24, bold=True, color_hex=INK)
    add_text(
        slide,
        0.65,
        7.05,
        8,
        0.3,
        "AgriGuard  |  AI Crop Disease Detection & Care",
        size=9,
        color_hex=SLATE,
    )
    add_text(slide, 11.5, 7.05, 1.15, 0.3, f"{num} / {total}", size=9, color_hex=SLATE, align=PP_ALIGN.RIGHT)


def build_pptx() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, FOREST_DARK)
    add_box(s1, 0.75, 0.9, 3.6, 0.36, EMERALD)
    add_text(s1, 0.9, 0.94, 3.4, 0.3, "LIGHTWEIGHT CNN  •  SECURITY-FIRST AI", size=10, bold=True, color_hex=FOREST_DARK)
    add_text(s1, 0.75, 1.55, 10, 0.75, "AgriGuard", size=42, bold=True, color_hex=WHITE)
    add_text(s1, 0.75, 2.25, 11, 0.55, "AI Crop Disease Detection, Medicine & Care", size=24, bold=True, color_hex=WHITE)
    add_text(
        s1,
        0.75,
        2.95,
        8.5,
        0.9,
        "Converting unstructured leaf photos into verified 38-class diagnoses, treatment plans, and organic care — processed 100% in memory with zero-disk privacy.",
        size=14,
        color_hex="#D1FAE5",
    )
    add_text(s1, 0.75, 4.7, 4, 0.3, "PROJECT TEAM", size=11, bold=True, color_hex="#A7F3D0")
    for idx, (name, reg) in enumerate(TEAM):
        cx = 0.75 + idx * 4.05
        add_box(s1, cx, 5.1, 3.8, 1.2, "#16432F", "#2A684B")
        add_text(s1, cx + 0.25, 5.28, 3.3, 0.4, name, size=16, bold=True, color_hex=WHITE)
        add_text(s1, cx + 0.25, 5.72, 3.3, 0.35, f"Reg No: {reg}", size=12, color_hex="#A7F3D0")

    # Slide 2: Problem & Solution
    s2 = prs.slides.add_slide(blank)
    ppt_header(s2, "01 / Problem & Solution", "Why Farmers Need Fast, Reliable Leaf Diagnostics", 2)
    add_box(s2, 0.65, 1.35, 5.8, 5.4, BEIGE_CARD, LINE)
    add_text(s2, 0.9, 1.55, 5, 0.4, "The Problem", size=16, bold=True, color_hex="#B91C1C")
    add_text(
        s2,
        0.9,
        2.05,
        5.3,
        4.4,
        "• Late Disease Detection: Fungal, bacterial, and viral blights spread rapidly before agronomists visit.\n\n"
        "• Hardware Constraints: Farmers use budget phones/laptops without GPUs.\n\n"
        "• Unstructured Field Data: Raw leaf photos vary in lighting, framing, and background clutter.\n\n"
        "• Security Risks: Unvalidated uploads risk malware, XSS, decompression bombs, and GPS/EXIF leaks.",
        size=12,
        color_hex=SLATE,
    )
    add_box(s2, 6.85, 1.35, 5.8, 5.4, WHITE, LINE)
    add_text(s2, 7.1, 1.55, 5, 0.4, "Our Solution: AgriGuard", size=16, bold=True, color_hex=FOREST)
    add_text(
        s2,
        7.1,
        2.05,
        5.3,
        4.4,
        "• Lightweight CNN (MobileNetV2): 97.39% test accuracy across 38 classes on CPU.\n\n"
        "• Actionable Medicine & Care: Deterministic 38-class Knowledge Base (medicine, organic care, prevention).\n\n"
        "• Interactive Leaf Framing: Pan & zoom cropper isolates the leaf from farm backgrounds.\n\n"
        "• Zero-Storage Security: In-memory validation, EXIF stripping, magic-byte checks, CSP & Fetch isolation.",
        size=12,
        color_hex=SLATE,
    )

    # Slide 3: Dataset & Pipeline
    s3 = prs.slides.add_slide(blank)
    ppt_header(s3, "02 / Dataset & Data Pipeline", "PlantVillage Dataset & Unstructured-to-Structured Flow", 3)
    for i, (num, lbl) in enumerate([("54,305", "Verified Color Images"), ("38", "Crop & Disease Classes"), ("70 / 15 / 15", "Train / Val / Test"), ("0", "Corrupt Images")]):
        sx = 0.65 + i * 3.05
        add_box(s3, sx, 1.35, 2.85, 1.25, WHITE, LINE)
        add_text(s3, sx + 0.2, 1.5, 2.5, 0.5, num, size=24, bold=True, color_hex=FOREST)
        add_text(s3, sx + 0.2, 2.08, 2.5, 0.35, lbl, size=11, color_hex=SLATE)

    add_box(s3, 0.65, 2.85, 12.0, 2.0, BEIGE_CARD, LINE)
    add_text(s3, 0.9, 3.0, 10, 0.35, "Unstructured Input  ->  Structured Output", size=14, bold=True, color_hex=FOREST)
    for i, (st, sd) in enumerate([
        ("1. Unstructured Input", "Raw JPEG/PNG/WEBP leaf pixels (160x160 RGB) uploaded by farmer."),
        ("2. CNN Feature Extraction", "Frozen MobileNetV2 extracts 1,280-dim leaf & lesion features."),
        ("3. Structured JSON Output", "Fixed schema: crop, condition, confidence, medicine, care, prevention."),
    ]):
        bx = 0.9 + i * 3.9
        add_box(s3, bx, 3.45, 3.65, 1.15, WHITE, LINE)
        add_text(s3, bx + 0.15, 3.55, 3.35, 0.3, st, size=11, bold=True, color_hex=INK)
        add_text(s3, bx + 0.15, 3.88, 3.35, 0.65, sd, size=10, color_hex=SLATE)

    add_box(s3, 0.65, 5.1, 12.0, 1.65, WHITE, LINE)
    add_text(s3, 0.9, 5.25, 10, 0.35, "Split Integrity & Class Imbalance Handling", size=13, bold=True, color_hex=FOREST)
    add_text(
        s3,
        0.9,
        5.65,
        11.5,
        0.9,
        "• Stratified splits: 38,013 Train | 8,146 Validation | 8,146 Held-out Test (seed=42) — zero data leakage.\n"
        "• Class range: 152 images (Potato___healthy) up to 5,507 images (Orange___Huanglongbing) handled via balanced class weights.",
        size=11,
        color_hex=SLATE,
    )

    # Slide 4: Model Architecture
    s4 = prs.slides.add_slide(blank)
    ppt_header(s4, "03 / Model Architecture", "Why Lightweight CNN Transfer Learning (MobileNetV2)", 4)
    add_box(s4, 0.65, 1.35, 7.2, 5.4, WHITE, LINE)
    add_text(s4, 0.9, 1.55, 6.5, 0.4, "Two-Stage Transfer Learning Pipeline", size=15, bold=True, color_hex=FOREST)
    add_text(
        s4,
        0.9,
        2.05,
        6.7,
        4.4,
        "• Input Layer: 160x160x3 RGB image normalized via MobileNetV2 preprocess_input.\n\n"
        "• Pretrained Backbone: MobileNetV2 (ImageNet weights, depthwise separable convolutions, global avg pooling -> 1,280 features).\n\n"
        "• Classifier Head: BatchNorm -> Dropout(0.3) -> Dense(256, ReLU) -> Dropout(0.3) -> Dense(38, Softmax).\n\n"
        "• Training Strategy: Cached bottleneck features once; trained head for 30 epochs with Adam & EarlyStopping.",
        size=12,
        color_hex=SLATE,
    )
    add_box(s4, 8.15, 1.35, 4.5, 5.4, FOREST)
    add_text(s4, 8.4, 1.55, 4, 0.4, "Why Lightweight CNN?", size=16, bold=True, color_hex=WHITE)
    add_text(
        s4,
        8.4,
        2.1,
        4.0,
        4.2,
        "✓ Runs fast on standard CPU (no GPU needed).\n\n"
        "✓ Compact ~3.4M params (~14 MB) vs heavy VGG16 (138M) or ResNet50 (25M).\n\n"
        "✓ Lower overfitting risk on smaller classes.\n\n"
        "✓ Low-latency inference for web & mobile.",
        size=12,
        color_hex="#D1FAE5",
    )

    # Slide 5: Evaluation
    s5 = prs.slides.add_slide(blank)
    ppt_header(s5, "04 / Evaluation & Iterative Testing", "Held-Out Test Results & Real-World Generalization", 5)
    for i, (val, lbl) in enumerate([("97.39%", "Test Accuracy (8,146 imgs)"), ("0.9631", "Macro F1 Score"), ("0.9738", "Weighted F1 Score"), ("97.04%", "Best Val Accuracy")]):
        mx = 0.65 + i * 3.05
        add_box(s5, mx, 1.35, 2.85, 1.25, WHITE, LINE)
        add_text(s5, mx + 0.2, 1.5, 2.5, 0.5, val, size=24, bold=True, color_hex=EMERALD if i == 0 else FOREST)
        add_text(s5, mx + 0.2, 2.08, 2.5, 0.35, lbl, size=11, color_hex=SLATE)

    add_box(s5, 0.65, 2.85, 5.8, 3.9, BEIGE_CARD, LINE)
    add_text(s5, 0.9, 3.05, 5, 0.35, "Lowest 5 Classes (Baseline Test F1)", size=14, bold=True, color_hex=FOREST)
    add_text(
        s5,
        0.9,
        3.5,
        5.3,
        3.0,
        "• Corn Gray Leaf Spot (n=77):  F1 = 0.8250\n\n"
        "• Potato Healthy (n=23):  F1 = 0.8293\n\n"
        "• Tomato Early Blight (n=150):  F1 = 0.8385\n\n"
        "• Corn Northern Leaf Blight (n=147):  F1 = 0.9028\n\n"
        "• Tomato Target Spot (n=211):  F1 = 0.9082",
        size=11,
        color_hex=INK,
    )
    add_box(s5, 6.85, 2.85, 5.8, 3.9, WHITE, LINE)
    add_text(s5, 7.1, 3.05, 5, 0.35, "Iterative Retraining & Field Testing", size=14, bold=True, color_hex=FOREST)
    add_text(
        s5,
        7.1,
        3.5,
        5.3,
        3.0,
        "• Natural-BG Fine-Tune (4 epochs): 84.14% clean test, 77.53% synthetic outdoor-BG.\n\n"
        "• Potato + BG Fine-Tune (4 epochs): 94.62% test accuracy (0.9238 Macro F1).\n\n"
        "• PlantDoc Field Test: Studio-trained models drop on cluttered backgrounds.\n\n"
        "• Product Fix: Kept 97.39% model + built interactive pan/zoom Leaf Cropper in UI.",
        size=11,
        color_hex=SLATE,
    )

    # Slide 6: Security
    s6 = prs.slides.add_slide(blank)
    ppt_header(s6, "05 / Security Architecture", "Defense-in-Depth Security for Farmer & App Data", 6)
    sec_cards = [
        ("01  Magic-Byte & Decompression Guard", "5 MB hard upload cap, 25M-pixel limit against decompression bombs, Pillow img.verify() for JPEG/PNG/WEBP only."),
        ("02  Zero-Disk In-Memory Processing", "Decoded in RAM via BytesIO, pixels re-encoded to strip EXIF/GPS metadata, 0 bytes saved to disk."),
        ("03  CSP, Fetch Metadata & XSS Defense", "Strict CSP (script-src 'self', frame-ancestors 'none'), X-Frame-Options: DENY, Sec-Fetch-Site isolation, textContent DOM."),
        ("04  Deterministic Medicine Knowledge Base", "Curated 38-class JSON Knowledge Base prevents LLM hallucination on chemical/fungicide guidance; Swagger disabled."),
    ]
    for i, (st, sb) in enumerate(sec_cards):
        cx = 0.65 + (i % 2) * 6.15
        cy = 1.35 + (i // 2) * 2.75
        add_box(s6, cx, cy, 5.85, 2.5, WHITE, LINE)
        add_text(s6, cx + 0.25, cy + 0.25, 5.35, 0.4, st, size=14, bold=True, color_hex=FOREST)
        add_text(s6, cx + 0.25, cy + 0.8, 5.35, 1.5, sb, size=12, color_hex=SLATE)

    # Slide 7: Features
    s7 = prs.slides.add_slide(blank)
    ppt_header(s7, "06 / Web Application Features", "AgriGuard Web Platform: Leaf Analyzer, Medicine & Care", 7)
    add_box(s7, 0.65, 1.35, 5.8, 5.4, WHITE, LINE)
    add_text(s7, 0.9, 1.55, 5.3, 0.4, "1. Upload & Frame Leaf (Frontend)", size=15, bold=True, color_hex=FOREST)
    add_text(
        s7,
        0.9,
        2.05,
        5.3,
        4.4,
        "• Click or Drag-and-Drop upload (JPEG, PNG, WEBP up to 5 MB).\n\n"
        "• Interactive Canvas Cropper: drag to center the leaf & zoom (1x–3x) to remove background clutter.\n\n"
        "• Geneex-inspired eco-tech UI: deep forest green, emerald, warm beige, scroll reveal animations.",
        size=12,
        color_hex=SLATE,
    )
    add_box(s7, 6.85, 1.35, 5.8, 5.4, WHITE, LINE)
    add_text(s7, 7.1, 1.55, 5.3, 0.4, "2. Diagnosis, Medicine & Care Output", size=15, bold=True, color_hex=FOREST)
    add_text(
        s7,
        7.1,
        2.05,
        5.3,
        4.4,
        "• Crop, pathogen type, severity badge, and Top-3 confidence bars.\n\n"
        "• Detailed Leaf & Condition Description + Visual Symptoms.\n\n"
        "• Recommended Medicine (fungicides/bactericides/miticides).\n\n"
        "• Organic & Field Care + Prevention & Spread Control.",
        size=12,
        color_hex=SLATE,
    )

    # Slide 8: Research Papers
    s8 = prs.slides.add_slide(blank)
    ppt_header(s8, "07 / Literature Review (2025 - 2026)", "Recent Research Papers (2025–2026)", 8)
    for idx, (venue, title, summary) in enumerate(PAPERS_2025_2026):
        ry = 1.28 + idx * 0.8
        add_box(s8, 0.65, ry, 12.0, 0.72, WHITE if idx % 2 == 0 else BEIGE_CARD, LINE)
        add_text(s8, 0.82, ry + 0.06, 11.6, 0.28, f"[{idx + 1}] {venue} — {title}", size=10, bold=True, color_hex=FOREST)
        add_text(s8, 0.82, ry + 0.36, 11.6, 0.3, summary, size=9.5, color_hex=SLATE)

    # Slide 9: Conclusion
    s9 = prs.slides.add_slide(blank)
    ppt_header(s9, "08 / Conclusion & Future Scope", "Conclusion & Future Roadmap", 9)
    add_box(s9, 0.65, 1.35, 5.8, 4.4, FOREST)
    add_text(s9, 0.9, 1.55, 5, 0.4, "Key Takeaways", size=16, bold=True, color_hex=WHITE)
    add_text(
        s9,
        0.9,
        2.1,
        5.3,
        3.4,
        "✓ 97.39% test accuracy (0.9631 Macro F1) across 38 PlantVillage classes using MobileNetV2.\n\n"
        "✓ Complete farmer workflow: leaf framing -> diagnosis -> medicine & organic care.\n\n"
        "✓ Hardened against web & upload threats with zero-disk in-memory processing and strict CSP.",
        size=12,
        color_hex="#D1FAE5",
    )
    add_box(s9, 6.85, 1.35, 5.8, 4.4, WHITE, LINE)
    add_text(s9, 7.1, 1.55, 5, 0.4, "Future Scope", size=16, bold=True, color_hex=FOREST)
    add_text(
        s9,
        7.1,
        2.1,
        5.3,
        3.4,
        "-> Integrate multi-domain field datasets (e.g., PlantDoc) with knowledge distillation & INT8 quantization.\n\n"
        "-> Add Grad-CAM visual heatmaps to highlight diseased leaf regions.\n\n"
        "-> Multilingual farmer interfaces & offline PWA / TFLite mobile deployment.",
        size=12,
        color_hex=SLATE,
    )
    add_box(s9, 0.65, 6.0, 12.0, 0.75, BEIGE_CARD, LINE)
    add_text(
        s9,
        0.8,
        6.2,
        11.7,
        0.4,
        "Team: Rohith R (25CU0310134)   •   R Lathish Kumar (25CU0310139)   •   S Siva Guru (25CU0310136)",
        size=12,
        bold=True,
        color_hex=FOREST,
        align=PP_ALIGN.CENTER,
    )

    prs.save(str(PPTX_OUT))
    print(f"Saved PPTX -> {PPTX_OUT}")


if __name__ == "__main__":
    build_pdf()
    build_pptx()
