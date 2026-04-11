"""
SecureScan — Aadhaar & PAN Redaction Tool
==========================================
Requirements:
    pip install streamlit opencv-python pytesseract pillow numpy streamlit-drawable-canvas

Also install Tesseract OCR:
    https://github.com/UB-Mannheim/tesseract/wiki
"""

import streamlit as st
import streamlit.components.v1 as components
import cv2
import pytesseract
import numpy as np
import re
import base64
from io import BytesIO
from PIL import Image


# ─── Tesseract Path ─────────────────────────────────────────────────────────
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(page_title="SecureScan", page_icon="🛡️", layout="centered")

# ─── CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@400;500&display=swap');

  html, body, [class*="css"] { font-family: 'Syne', sans-serif; background-color: #080c10; color: #e2eaf4; }
  .stApp {
    background: radial-gradient(ellipse at 20% 20%, #0d1f2d 0%, #080c10 60%),
                radial-gradient(ellipse at 80% 80%, #001a12 0%, transparent 60%);
    background-color: #080c10;
  }

  /* Hero */
  .hero-section { text-align: center; padding: 3rem 1rem 1.5rem 1rem; }
  .hero-badge {
    display: inline-block; font-size: 0.75rem; font-family: 'DM Mono', monospace;
    letter-spacing: 0.2em; text-transform: uppercase; color: #00ffe0;
    background: #00ffe010; border: 1px solid #00ffe044;
    padding: 0.3rem 0.9rem; border-radius: 2rem; margin-bottom: 1.2rem;
  }
  .hero-title {
    font-size: 3.5rem; font-weight: 800; line-height: 1.1; margin: 0.5rem 0;
    background: linear-gradient(135deg, #ffffff 30%, #00ffe0 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
  }
  .hero-sub { font-size: 1rem; color: #6b8ca4; margin-top: 0.75rem; }
  .shield-icon { font-size: 3rem; display: block; margin-bottom: 0.5rem; filter: drop-shadow(0 0 20px #00ffe055); }

  /* Pills */
  .feature-row { display: flex; justify-content: center; gap: 0.75rem; flex-wrap: wrap; margin: 1.5rem 0 2rem 0; }
  .feature-pill {
    background: #0d1f2d; border: 1px solid #1a3a4a; border-radius: 2rem;
    padding: 0.4rem 1rem; font-size: 0.78rem; color: #7eb8cc;
    font-family: 'DM Mono', monospace; display: inline-flex; align-items: center; gap: 0.4rem;
  }
  .pill-dot { width: 6px; height: 6px; background: #00ffe0; border-radius: 50%; display: inline-block; box-shadow: 0 0 6px #00ffe0; }

  /* Labels */
  .upload-label {
    font-size: 0.72rem; font-family: 'DM Mono', monospace; letter-spacing: 0.15em;
    text-transform: uppercase; color: #4a7a8a; margin-bottom: 0.5rem; display: block;
  }

  /* File uploader */
  [data-testid="stFileUploader"] { border: 1.5px dashed #1e3a4a !important; border-radius: 12px !important; background: #0a1520 !important; padding: 1rem !important; }
  [data-testid="stFileUploader"]:hover { border-color: #00ffe055 !important; }
  [data-testid="stFileUploaderDropzone"] { background: transparent !important; color: #4a7a8a !important; }

  /* Buttons */
  div[data-testid="stButton"] > button {
    width: 100%; background: linear-gradient(135deg, #00ffe0 0%, #00b4d8 100%);
    color: #080c10; font-family: 'Syne', sans-serif; font-weight: 700;
    font-size: 0.95rem; letter-spacing: 0.08em; text-transform: uppercase;
    border: none; border-radius: 10px; padding: 0.75rem 2rem;
    box-shadow: 0 0 30px #00ffe025; margin-top: 0.5rem; transition: all 0.2s ease;
  }
  div[data-testid="stButton"] > button:hover { transform: translateY(-2px); box-shadow: 0 0 50px #00ffe040; }

  /* Stats */
  .stats-row { display: flex; gap: 1rem; margin: 1.2rem 0; }
  .stat-box { flex: 1; background: #0d1f2d; border: 1px solid #1a3a4a; border-radius: 10px; padding: 0.9rem; text-align: center; }
  .stat-number { font-size: 1.8rem; font-weight: 800; color: #00ffe0; line-height: 1; }
  .stat-label { font-size: 0.7rem; color: #4a7a8a; font-family: 'DM Mono', monospace; margin-top: 0.3rem; letter-spacing: 0.1em; text-transform: uppercase; }

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] { background: #0a1520; border-radius: 10px; padding: 4px; gap: 4px; border: 1px solid #1a3a4a; }
  .stTabs [data-baseweb="tab"] { background: transparent; color: #4a7a8a; border-radius: 8px; font-family: 'DM Mono', monospace; font-size: 0.8rem; letter-spacing: 0.1em; padding: 0.5rem 1.2rem; border: none; }
  .stTabs [aria-selected="true"] { background: #00ffe015 !important; color: #00ffe0 !important; border: 1px solid #00ffe040 !important; }
  .stTabs [data-baseweb="tab-panel"] { padding: 0; margin-top: 1rem; }

  /* Info box */
  .info-box { background: #001a2a; border: 1px solid #00ffe020; border-radius: 10px; padding: 1rem 1.2rem; font-size: 0.82rem; color: #7eb8cc; margin-bottom: 1rem; line-height: 1.6; }

  /* Divider & footer */
  hr { border-color: #1a3a4a !important; margin: 2rem 0 !important; }
  .footer { text-align: center; font-size: 0.72rem; font-family: 'DM Mono', monospace; color: #2a4a5a; padding: 2rem 0 1rem 0; letter-spacing: 0.08em; }

  /* Hide Streamlit branding */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 0 !important; max-width: 780px !important; }
</style>
""", unsafe_allow_html=True)


# ─── Hero ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-section">
  <span class="shield-icon">🛡️</span>
  <div class="hero-badge">Privacy Protection Tool</div>
  <div class="hero-title">SecureScan</div>
  <div class="hero-sub">Detect and redact Aadhaar & PAN numbers — with manual control</div>
</div>
<div class="feature-row">
  <div class="feature-pill"><span class="pill-dot"></span> Aadhaar Detection</div>
  <div class="feature-pill"><span class="pill-dot"></span> PAN Detection</div>
  <div class="feature-pill"><span class="pill-dot"></span> Before/After Slider</div>
  <div class="feature-pill"><span class="pill-dot"></span> Manual Redact Mode</div>
  <div class="feature-pill"><span class="pill-dot"></span> Local Processing</div>
</div>
""", unsafe_allow_html=True)


# ─── Helpers ────────────────────────────────────────────────────────────────

def img_to_b64(img_rgb: np.ndarray) -> str:
    pil = Image.fromarray(img_rgb)
    buf = BytesIO()
    pil.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def stitch_tokens(data):
    lines = {}
    for i in range(len(data['text'])):
        if int(data['conf'][i]) < 30:
            continue
        text = data['text'][i].strip()
        if not text:
            continue
        key = (data['block_num'][i], data['line_num'][i])
        lines.setdefault(key, []).append({
            'text': text,
            'left': data['left'][i],
            'top':  data['top'][i],
            'w':    data['width'][i],
            'h':    data['height'][i],
        })
    return lines


def merge_boxes(tokens):
    x  = min(t['left'] for t in tokens)
    y  = min(t['top']  for t in tokens)
    x2 = max(t['left'] + t['w'] for t in tokens)
    y2 = max(t['top']  + t['h'] for t in tokens)
    return x, y, x2 - x, y2 - y


def find_sensitive_regions(data):
    regions = []
    lines   = stitch_tokens(data)
    AADHAAR_FULL   = re.compile(r'^\d{12}$')
    AADHAAR_SPACED = re.compile(r'^\d{4}\s\d{4}\s\d{4}$')
    PAN            = re.compile(r'^[A-Z]{5}\d{4}[A-Z]$')

    for tokens in lines.values():
        # ── Single-token matches (no early-exit so sliding window still runs) ──
        for t in tokens:
            txt = t['text'].replace(' ', '')
            if AADHAAR_FULL.match(txt) or AADHAAR_SPACED.match(t['text']):
                regions.append((t['left'], t['top'], t['w'], t['h'], 'Aadhaar'))
            elif PAN.match(t['text'].upper()):
                regions.append((t['left'], t['top'], t['w'], t['h'], 'PAN'))

        # ── Multi-token sliding window (catches split 4-4-4 across tokens) ──
        for window in range(2, min(6, len(tokens) + 1)):
            for start in range(len(tokens) - window + 1):
                group  = tokens[start:start + window]
                joined = ''.join(t['text'] for t in group)
                spaced = ' '.join(t['text'] for t in group)
                if AADHAAR_FULL.match(joined) or AADHAAR_SPACED.match(spaced):
                    x, y, w, h = merge_boxes(group)
                    regions.append((x, y, w, h, 'Aadhaar'))
    return regions


def deduplicate_regions(regions, tolerance=30):
    """
    Remove near-duplicate bounding boxes (same number detected twice
    by different OCR passes). Two boxes are considered duplicates if
    their top-left corners are within `tolerance` pixels of each other.
    """
    unique = []
    for r in regions:
        x1, y1 = r[0], r[1]
        is_dup = False
        for u in unique:
            if abs(x1 - u[0]) < tolerance and abs(y1 - u[1]) < tolerance:
                is_dup = True
                break
        if not is_dup:
            unique.append(r)
    return unique


def apply_redactions(img_cv, regions, padding=6):
    result = img_cv.copy()
    for (x, y, w, h, *_) in regions:
        x1 = max(x - padding, 0);          y1 = max(y - padding, 0)
        x2 = min(x + w + padding, result.shape[1])
        y2 = min(y + h + padding, result.shape[0])
        roi   = result[y1:y2, x1:x2]
        small = cv2.resize(roi, (max(1, roi.shape[1] // 12), max(1, roi.shape[0] // 4)))
        result[y1:y2, x1:x2] = cv2.resize(small, (roi.shape[1], roi.shape[0]),
                                           interpolation=cv2.INTER_NEAREST)
        overlay = result[y1:y2, x1:x2].copy()
        overlay[:] = (0, 20, 15)
        result[y1:y2, x1:x2] = cv2.addWeighted(result[y1:y2, x1:x2], 0.35, overlay, 0.65, 0)
    return result


def run_ocr(img_cv):
    """
    Run OCR in three passes with different page segmentation modes:
      psm 6  - uniform text block (main body)
      psm 11 - sparse text, finds text anywhere (headers/footers/strips)
      psm 3  - fully automatic, no OSD (catches remaining areas)
    Merge all found regions then deduplicate by proximity.
    """
    gray   = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    sharp  = cv2.filter2D(gray, -1, kernel)

    all_regions = []
    for psm in ('6', '11', '3'):
        data = pytesseract.image_to_data(
            sharp,
            output_type=pytesseract.Output.DICT,
            config=f'--oem 3 --psm {psm}'
        )
        all_regions.extend(find_sensitive_regions(data))

    return deduplicate_regions(all_regions)


def make_download_button(img_rgb, label, filename):
    buf = BytesIO()
    Image.fromarray(img_rgb).save(buf, format="PNG")
    st.download_button(label=label, data=buf.getvalue(),
                       file_name=filename, mime="image/png")


# ─── Before/After Slider ─────────────────────────────────────────────────────

def before_after_slider(original_rgb, redacted_rgb, height=500):
    orig_b64 = img_to_b64(original_rgb)
    redt_b64 = img_to_b64(redacted_rgb)
    html = f"""
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{ background: transparent; }}
      .slider-wrap {{
        position: relative; width: 100%; height: {height}px;
        overflow: hidden; border-radius: 12px;
        border: 1px solid #1a3a4a; cursor: ew-resize; user-select: none;
      }}
      .slider-img {{
        position: absolute; top: 0; left: 0;
        width: 100%; height: 100%; object-fit: contain; background: #080c10;
      }}
      .slider-img.redacted {{ clip-path: inset(0 50% 0 0); }}
      .divider {{
        position: absolute; top: 0; left: 50%; width: 2px; height: 100%;
        background: #00ffe0; box-shadow: 0 0 12px #00ffe0; z-index: 10; pointer-events: none;
      }}
      .handle {{
        position: absolute; top: 50%; left: 50%;
        transform: translate(-50%, -50%);
        width: 40px; height: 40px; border-radius: 50%;
        background: #00ffe0; box-shadow: 0 0 20px #00ffe055;
        display: flex; align-items: center; justify-content: center;
        z-index: 11; pointer-events: none;
      }}
      .handle svg {{ width: 20px; height: 20px; fill: #080c10; }}
      .label {{
        position: absolute; top: 12px; font-family: monospace;
        font-size: 0.65rem; letter-spacing: 0.12em; text-transform: uppercase;
        background: #080c10cc; border: 1px solid #1a3a4a;
        padding: 4px 10px; border-radius: 20px; z-index: 12; pointer-events: none;
      }}
      .label-before {{ left: 14px; color: #7eb8cc; }}
      .label-after  {{ right: 14px; color: #00ffe0; }}
    </style>
    <div class="slider-wrap" id="wrap">
      <img class="slider-img" src="data:image/png;base64,{orig_b64}" />
      <img class="slider-img redacted" id="redacted" src="data:image/png;base64,{redt_b64}" />
      <div class="divider" id="divider"></div>
      <div class="handle" id="handle">
        <svg viewBox="0 0 24 24"><path d="M8 5l-7 7 7 7V5zm8 0v14l7-7-7-7z"/></svg>
      </div>
      <div class="label label-before">Original</div>
      <div class="label label-after">Redacted</div>
    </div>
    <script>
      const wrap     = document.getElementById('wrap');
      const redacted = document.getElementById('redacted');
      const divider  = document.getElementById('divider');
      const handle   = document.getElementById('handle');
      let dragging   = false;

      function setPos(clientX) {{
        const rect = wrap.getBoundingClientRect();
        let pct = (clientX - rect.left) / rect.width;
        pct = Math.max(0.02, Math.min(0.98, pct));
        redacted.style.clipPath = `inset(0 ${{(100 - pct*100).toFixed(1)}}% 0 0)`;
        divider.style.left = handle.style.left = (pct * 100).toFixed(1) + '%';
      }}

      wrap.addEventListener('mousedown',  e => {{ dragging = true; setPos(e.clientX); }});
      wrap.addEventListener('touchstart', e => {{ dragging = true; setPos(e.touches[0].clientX); }}, {{passive:true}});
      window.addEventListener('mousemove',  e => {{ if (dragging) setPos(e.clientX); }});
      window.addEventListener('touchmove',  e => {{ if (dragging) setPos(e.touches[0].clientX); }}, {{passive:true}});
      window.addEventListener('mouseup',  () => dragging = false);
      window.addEventListener('touchend', () => dragging = false);
    </script>
    """
    components.html(html, height=height + 10)


# ─── Main UI ─────────────────────────────────────────────────────────────────

st.markdown('<span class="upload-label">Step 1 — Upload your ID document</span>', unsafe_allow_html=True)
uploaded_file = st.file_uploader("Upload", type=["jpg", "png", "jpeg"], label_visibility="collapsed")

st.markdown("""
<div style="
  background: #000d08;
  border: 1px solid #00ffe022;
  border-left: 3px solid #00ffe0;
  border-radius: 10px;
  padding: 0.85rem 1.2rem;
  margin-top: 1rem;
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
">
  <span style="font-size: 1.2rem; margin-top: 1px;">🔒</span>
  <div>
    <div style="font-family: 'Syne', sans-serif; font-weight: 700; color: #00ffe0; font-size: 0.85rem; margin-bottom: 0.3rem; letter-spacing: 0.04em;">
      Zero Retention Guarantee
    </div>
    <div style="font-size: 0.8rem; color: #5a8a9a; line-height: 1.6; font-family: 'DM Mono', monospace;">
      Your uploaded image is processed entirely in <b style="color:#7eb8cc">temporary memory</b> and is 
      <b style="color:#7eb8cc">never saved</b> to any server, disk, or database. 
      It is permanently deleted the moment your session ends.
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

if uploaded_file:
    image   = Image.open(uploaded_file).convert("RGB")
    img_arr = np.array(image)
    img_cv  = cv2.cvtColor(img_arr, cv2.COLOR_RGB2BGR)

    # Reset state when a new file is uploaded
    if st.session_state.get("last_file") != uploaded_file.name:
        st.session_state.redacted_rgb  = None
        st.session_state.ai_regions    = []
        st.session_state.manual_result = None
        st.session_state.last_file     = uploaded_file.name

    st.markdown('<span class="upload-label" style="margin-top:1.5rem;display:block">Step 2 — Auto-Redact</span>', unsafe_allow_html=True)

    if st.button("🔒  Scan & Redact Sensitive Information"):
        with st.spinner("Running OCR and detecting patterns..."):
            regions    = run_ocr(img_cv)
            result_cv  = apply_redactions(img_cv, regions)
            result_rgb = cv2.cvtColor(result_cv, cv2.COLOR_BGR2RGB)
        st.session_state.ai_regions   = regions
        st.session_state.redacted_rgb = result_rgb

    if st.session_state.get("redacted_rgb") is not None:
        regions    = st.session_state.ai_regions
        result_rgb = st.session_state.redacted_rgb

        aadhaar_count = sum(1 for r in regions if r[4] == 'Aadhaar')
        pan_count     = sum(1 for r in regions if r[4] == 'PAN')
        total         = len(regions)

        if total > 0:
            st.success(f"✅  {total} sensitive pattern(s) detected and redacted automatically.")
        else:
            st.warning("⚠️  No Aadhaar or PAN detected. Use Manual Redact tab if needed.")

        st.markdown(f"""
        <div class="stats-row">
          <div class="stat-box"><div class="stat-number">{total}</div><div class="stat-label">Auto Redacted</div></div>
          <div class="stat-box"><div class="stat-number">{aadhaar_count}</div><div class="stat-label">Aadhaar Found</div></div>
          <div class="stat-box"><div class="stat-number">{pan_count}</div><div class="stat-label">PAN Found</div></div>
        </div>
        """, unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["🔍  Before / After Comparison", "✏️  Manual Redact"])

        # ── TAB 1: Before/After Slider ───────────────────────────────────
        with tab1:
            st.markdown('<div class="info-box">Drag the slider left or right to compare the original document with the auto-redacted version.</div>', unsafe_allow_html=True)
            img_h = image.size[1]
            img_w = image.size[0]
            slider_h = min(600, max(300, int(500 * img_h / max(img_w, 1))))
            before_after_slider(img_arr, result_rgb, height=slider_h)
            st.markdown("<br>", unsafe_allow_html=True)
            make_download_button(result_rgb, "⬇  Download Auto-Redacted Image", "securescan_auto_redacted.png")

        # ── TAB 2: Manual Redact (no external dependency) ────────────────
        with tab2:
            iw, ih = image.size  # original image dimensions

            st.markdown(
                '<div class="info-box">'
                'Use the sliders to position a redaction box over any area the AI missed '
                'or incorrectly blurred. The preview updates live. '
                'Add as many boxes as you need, then download the final result.'
                '</div>',
                unsafe_allow_html=True
            )

            # Keep a list of committed manual boxes in session state
            if "manual_boxes" not in st.session_state:
                st.session_state.manual_boxes = []

            # ── Live preview with current slider values ───────────────────
            st.markdown('<span class="upload-label">Position the redaction box</span>', unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1:
                box_x = st.slider("Left edge (X)", 0, iw - 10, iw // 4, key="bx")
                box_w = st.slider("Width",         10, iw,     iw // 4, key="bw")
            with col2:
                box_y = st.slider("Top edge (Y)",  0, ih - 10, ih // 4, key="by")
                box_h = st.slider("Height",        10, ih,     ih // 8,  key="bh")

            # Clamp so box never goes out of bounds
            box_x2 = min(box_x + box_w, iw)
            box_y2 = min(box_y + box_h, ih)

            # Draw a live preview box (cyan outline) on the AI-redacted image
            preview = result_rgb.copy()
            cv2.rectangle(
                cv2.cvtColor(preview, cv2.COLOR_RGB2BGR),  # just for the draw call
                (box_x, box_y), (box_x2, box_y2),
                (0, 255, 224), 3
            )
            # Actually draw on the RGB copy directly
            preview_bgr = cv2.cvtColor(result_rgb.copy(), cv2.COLOR_RGB2BGR)
            cv2.rectangle(preview_bgr, (box_x, box_y), (box_x2, box_y2), (0, 255, 224), 3)
            # Also draw any already-committed boxes in filled redacted style
            if st.session_state.manual_boxes:
                committed_cv = apply_redactions(
                    preview_bgr,
                    [(b[0], b[1], b[2], b[3], "Manual") for b in st.session_state.manual_boxes]
                )
                cv2.rectangle(committed_cv, (box_x, box_y), (box_x2, box_y2), (0, 255, 224), 3)
                st.image(cv2.cvtColor(committed_cv, cv2.COLOR_BGR2RGB),
                         caption="Live Preview (cyan box = current selection)", use_container_width=True)
            else:
                st.image(cv2.cvtColor(preview_bgr, cv2.COLOR_BGR2RGB),
                         caption="Live Preview (cyan box = current selection)", use_container_width=True)

            st.markdown(f"📐 Box: X={box_x}, Y={box_y}, W={box_x2-box_x}, H={box_y2-box_y} px")

            col_add, col_clear = st.columns(2)
            with col_add:
                if st.button("➕  Add This Redaction Box"):
                    st.session_state.manual_boxes.append(
                        (box_x, box_y, box_x2 - box_x, box_y2 - box_y)
                    )
                    st.success(f"Box added! Total boxes: {len(st.session_state.manual_boxes)}")
            with col_clear:
                if st.button("🗑️  Clear All Manual Boxes"):
                    st.session_state.manual_boxes = []
                    st.session_state.manual_result = None
                    st.info("All manual boxes cleared.")

            if st.session_state.manual_boxes:
                st.markdown(f'<div class="info-box">✅ {len(st.session_state.manual_boxes)} box(es) queued. Click below to apply and generate your final image.</div>', unsafe_allow_html=True)

                if st.button("✅  Apply All Manual Redactions & Generate Final Image"):
                    img_cv_manual = cv2.cvtColor(result_rgb.copy(), cv2.COLOR_RGB2BGR)
                    manual_regions = [(b[0], b[1], b[2], b[3], "Manual") for b in st.session_state.manual_boxes]
                    final_cv  = apply_redactions(img_cv_manual, manual_regions)
                    final_rgb = cv2.cvtColor(final_cv, cv2.COLOR_BGR2RGB)
                    st.session_state.manual_result = final_rgb

            if st.session_state.get("manual_result") is not None:
                st.markdown("<br>", unsafe_allow_html=True)
                st.image(st.session_state.manual_result,
                         caption="Final Result (AI + Manual Redactions)",
                         use_container_width=True)
                make_download_button(
                    st.session_state.manual_result,
                    "⬇  Download Final Redacted Image",
                    "securescan_final.png"
                )

# ─── Footer ─────────────────────────────────────────────────────────────────
st.markdown("""
<hr/>
<div class="footer">
  🛡️ SECURESCAN &nbsp;·&nbsp; All processing is done locally &nbsp;·&nbsp; No data is uploaded or stored
</div>
""", unsafe_allow_html=True)
