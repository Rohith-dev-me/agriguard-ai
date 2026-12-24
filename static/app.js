const header = document.getElementById("siteHeader");
const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const fileLabel = document.getElementById("fileLabel");
const cropperWrap = document.getElementById("cropperWrap");
const cropCanvas = document.getElementById("cropCanvas");
const zoomRange = document.getElementById("zoomRange");
const resetCropBtn = document.getElementById("resetCropBtn");
const changePhotoBtn = document.getElementById("changePhotoBtn");
const analyzeBtn = document.getElementById("analyzeBtn");
const errorBox = document.getElementById("errorBox");

const emptyState = document.getElementById("emptyState");
const diagnosisCard = document.getElementById("diagnosisCard");
const step1Pill = document.getElementById("step1Pill");
const step2Pill = document.getElementById("step2Pill");
const diagCrop = document.getElementById("diagCrop");
const diagCondition = document.getElementById("diagCondition");
const diagBadge = document.getElementById("diagBadge");
const diagDesc = document.getElementById("diagDesc");
const diagSymptoms = document.getElementById("diagSymptoms");
const diagMedicine = document.getElementById("diagMedicine");
const diagOrganic = document.getElementById("diagOrganic");
const diagPrevention = document.getElementById("diagPrevention");
const altList = document.getElementById("altList");
const inferenceMeta = document.getElementById("inferenceMeta");

const ctx = cropCanvas.getContext("2d");
const MAX_BYTES = 5 * 1024 * 1024;
const ALLOWED_TYPES = new Set(["image/jpeg", "image/png", "image/webp"]);

let loadedImg = null;
let zoom = 1;
let offsetX = 0;
let offsetY = 0;
let dragging = false;
let lastX = 0;
let lastY = 0;

window.addEventListener("scroll", () => {
  header.classList.toggle("scrolled", window.scrollY > 36);
});

// Smooth time-based scroll reveal (triggers as each section enters viewport)
const revealEls = document.querySelectorAll(".reveal");
const io = new IntersectionObserver(
  (entries, observer) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add("revealed");
        observer.unobserve(entry.target);
      }
    }
  },
  { threshold: 0.08, rootMargin: "0px 0px -30px 0px" }
);
revealEls.forEach((el) => {
  el.classList.add("reveal-pending");
  io.observe(el);
});

function renderCropCanvas() {
  if (!loadedImg) return;
  const cw = cropCanvas.width;
  const ch = cropCanvas.height;
  ctx.clearRect(0, 0, cw, ch);

  const baseScale = Math.max(cw / loadedImg.width, ch / loadedImg.height);
  const scale = baseScale * zoom;
  const drawW = loadedImg.width * scale;
  const drawH = loadedImg.height * scale;

  const x = (cw - drawW) / 2 + offsetX;
  const y = (ch - drawH) / 2 + offsetY;
  ctx.drawImage(loadedImg, x, y, drawW, drawH);

  // Subtle framing guide
  ctx.strokeStyle = "rgba(255, 255, 255, 0.5)";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(12, 12, cw - 24, ch - 24);
}

function handleSelectedFile(file) {
  errorBox.textContent = "";
  if (!file) return;
  if (!ALLOWED_TYPES.has(file.type)) {
    errorBox.textContent = "Unsupported format. Please upload a JPEG, PNG, or WEBP image.";
    return;
  }
  if (file.size > MAX_BYTES) {
    errorBox.textContent = "File exceeds the 5 MB security limit.";
    return;
  }

  const objUrl = URL.createObjectURL(file);
  const img = new Image();
  img.onload = () => {
    URL.revokeObjectURL(objUrl);
    loadedImg = img;
    zoom = 1;
    offsetX = 0;
    offsetY = 0;
    zoomRange.value = "1";
    dropzone.style.display = "none";
    cropperWrap.classList.add("active");
    analyzeBtn.disabled = false;
    renderCropCanvas();
  };
  img.onerror = () => {
    URL.revokeObjectURL(objUrl);
    errorBox.textContent = "Could not decode image file.";
  };
  img.src = objUrl;
}

fileInput.addEventListener("change", () => handleSelectedFile(fileInput.files[0]));

["dragenter", "dragover"].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
});

["dragleave", "drop"].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
  });
});

dropzone.addEventListener("drop", (e) => {
  const file = e.dataTransfer?.files?.[0];
  if (file) handleSelectedFile(file);
});

zoomRange.addEventListener("input", () => {
  zoom = parseFloat(zoomRange.value);
  renderCropCanvas();
});

resetCropBtn.addEventListener("click", () => {
  loadedImg = null;
  fileInput.value = "";
  fileLabel.textContent = "Click or drag & drop a leaf photo";
  zoom = 1;
  offsetX = 0;
  offsetY = 0;
  zoomRange.value = "1";
  ctx.clearRect(0, 0, cropCanvas.width, cropCanvas.height);
  cropperWrap.classList.remove("active");
  dropzone.style.display = "";
  analyzeBtn.disabled = true;
  errorBox.textContent = "";
  diagnosisCard.classList.remove("active");
  emptyState.style.display = "";
  if (step1Pill) step1Pill.classList.add("active");
  if (step2Pill) step2Pill.classList.remove("active");
});

if (changePhotoBtn) {
  changePhotoBtn.addEventListener("click", () => {
    fileInput.value = "";
    fileInput.click();
  });
}

cropCanvas.addEventListener("pointerdown", (e) => {
  dragging = true;
  lastX = e.clientX;
  lastY = e.clientY;
  cropCanvas.setPointerCapture(e.pointerId);
});

cropCanvas.addEventListener("pointermove", (e) => {
  if (!dragging) return;
  offsetX += e.clientX - lastX;
  offsetY += e.clientY - lastY;
  lastX = e.clientX;
  lastY = e.clientY;
  renderCropCanvas();
});

cropCanvas.addEventListener("pointerup", () => {
  dragging = false;
});

function renderDiagnosis(data) {
  const d = data.diagnosis;
  diagCrop.textContent = `${d.crop} • ${d.pathogen || "Unknown pathogen"}`;
  diagCondition.textContent = d.condition;

  diagBadge.className = "status-badge";
  if (d.is_healthy) {
    diagBadge.classList.add("healthy");
    diagBadge.textContent = `Healthy (${d.confidence}%)`;
  } else if (d.severity === "Critical" || d.severity === "High") {
    diagBadge.classList.add("critical");
    diagBadge.textContent = `${d.severity} (${d.confidence}%)`;
  } else {
    diagBadge.classList.add("diseased");
    diagBadge.textContent = `${d.severity} (${d.confidence}%)`;
  }

  diagDesc.textContent = d.description || "";
  diagSymptoms.textContent = d.symptoms || "";
  diagMedicine.textContent = d.medicine || "";
  diagOrganic.textContent = d.organic_care || "";
  diagPrevention.textContent = d.prevention || "";

  altList.replaceChildren();
  data.predictions.forEach((p, idx) => {
    const row = document.createElement("div");
    row.className = "alt-row";

    const top = document.createElement("div");
    top.className = "alt-top";

    const name = document.createElement("span");
    name.textContent = `${idx + 1}. ${p.crop} — ${p.condition}`;

    const pct = document.createElement("span");
    pct.textContent = `${p.confidence}%`;

    top.appendChild(name);
    top.appendChild(pct);

    const track = document.createElement("div");
    track.className = "bar-track";
    const fill = document.createElement("div");
    fill.className = "bar-fill";
    fill.style.setProperty("--pct", `${Math.min(100, Math.max(0, p.confidence))}%`);
    track.appendChild(fill);

    row.appendChild(top);
    row.appendChild(track);
    altList.appendChild(row);
  });

  inferenceMeta.textContent = `Analyzed in-memory in ${data.inference_ms} ms • 0 bytes stored on server`;
  emptyState.style.display = "none";
  diagnosisCard.classList.add("active");
  if (step2Pill) step2Pill.classList.add("active");
  if (step1Pill) step1Pill.classList.remove("active");
}

analyzeBtn.addEventListener("click", async () => {
  if (!loadedImg) return;
  errorBox.textContent = "";
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Analyzing Leaf...";

  try {
    const blob = await new Promise((resolve) =>
      cropCanvas.toBlob(resolve, "image/jpeg", 0.92)
    );
    const form = new FormData();
    form.append("file", blob, "cropped-leaf.jpg");

    const res = await fetch("/predict", { method: "POST", body: form });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Prediction failed.");
    }
    renderDiagnosis(data);
  } catch (err) {
    errorBox.textContent = err.message;
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "Analyze Framed Leaf";
  }
});
