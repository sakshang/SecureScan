# 🛡️ SecureScan

**SecureScan** is a privacy protection tool that automatically detects and redacts sensitive information — like Aadhaar numbers and PAN card numbers — from uploaded ID card images. It also includes a manual redaction mode for any other sensitive area on any document.

All processing happens **locally on your machine**. No data is uploaded to any server.

---

## 📸 Features

- 🔍 **Auto-detection** of Aadhaar (12-digit) and PAN (AAAAA9999A format) numbers using OCR
- 🔁 **Triple-pass OCR** — runs Tesseract in 3 different modes to catch numbers in all areas of the card (header, body, footer strip)
- 🎛️ **Manual Redact Mode** — use sliders to position and apply redaction boxes over any area the AI missed, or over any other document type
- 🖼️ **Before/After Comparison Slider** — drag to compare original vs redacted side by side
- 📊 **Detection stats** — shows how many Aadhaar and PAN patterns were found
- ⬇️ **Download** the redacted image as a PNG
- 🔒 **100% local** — nothing leaves your computer

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| [Streamlit](https://streamlit.io/) | Web app framework |
| [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) | Text recognition from images |
| [pytesseract](https://github.com/madmaze/pytesseract) | Python wrapper for Tesseract |
| [OpenCV](https://opencv.org/) | Image processing and redaction |
| [Pillow](https://python-pillow.org/) | Image loading and export |
| [NumPy](https://numpy.org/) | Array operations on image data |

---

## ⚙️ How It Works

```
Upload Image
     │
     ▼
Image Sharpening (OpenCV)
     │
     ▼
Triple-Pass OCR (Tesseract psm 3, 6, 11)
     │
     ▼
Pattern Matching (Regex)
  ├── Aadhaar: \d{4} \d{4} \d{4}
  └── PAN:     [A-Z]{5}\d{4}[A-Z]
     │
     ▼
Deduplicate Regions
     │
     ▼
Apply Pixelated Redaction (OpenCV)
     │
     ▼
Display Before/After + Download
```

The app uses **three OCR passes** with different Tesseract page segmentation modes (PSM) because Aadhaar cards have the number printed in multiple areas with different layouts:
- `psm 6` — reads uniform text blocks (main body)
- `psm 11` — finds sparse text anywhere (header/footer strips)
- `psm 3` — fully automatic layout detection (catches the rest)

Results from all three passes are merged and deduplicated before redaction.

---

## 🚀 Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/SecureScan.git
cd SecureScan
```

### 2. Install Tesseract OCR

> ⚠️ This is a **system-level install** — it cannot be done via pip.

- **Windows:** Download installer from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
- **Mac:** `brew install tesseract`
- **Linux:** `sudo apt install tesseract-ocr`

After installing on Windows, make sure this path exists:
```
C:\Program Files\Tesseract-OCR\tesseract.exe
```
If Tesseract is installed elsewhere, update line 23 in `secure_scan.py`:
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Your\Path\To\tesseract.exe'
```

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run secure_scan.py
```

The app will open automatically in your browser at `http://localhost:8501`

---

## 📋 Requirements

```
streamlit==1.54.0
opencv-python==4.13.0.92
pytesseract==0.3.13
numpy==2.4.3
Pillow==12.1.1
```

---

## 🗂️ Project Structure

```
SecureScan/
│
├── secure_scan.py       # Main application
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

---

## 🧪 Supported Document Types

| Document | Auto-Detect | Manual Redact |
|----------|------------|---------------|
| Aadhaar Card | ✅ | ✅ |
| PAN Card | ✅ | ✅ |
| Passport | ❌ | ✅ |
| Driving Licence | ❌ | ✅ |
| Voter ID | ❌ | ✅ |
| Bank Statement | ❌ | ✅ |
| Marksheet / Report Card | ❌ | ✅ |
| Any scanned document | ❌ | ✅ |

---

## ⚠️ Limitations

- **Auto-detection is limited to Aadhaar and PAN numbers only** — other document types (Passport, Driving Licence, Voter ID, etc.) are not automatically detected and must be redacted manually using the Manual Redact tab
- Auto-detection accuracy depends on **image quality** — blurry or low-resolution scans may not be detected correctly
- Tesseract works best on **clear, high-contrast** images
- The Tesseract path in `secure_scan.py` is hardcoded for Windows — update it if you're on Mac/Linux (just use `tesseract` as the command)

---

## 🔮 Future Updates

- 🪪 **Auto-detection for more document types** — Driving Licence, Passport, Voter ID (EPIC), and bank account numbers using extended regex patterns
- 📄 **PDF support** — automatically redact multi-page scanned PDFs and export as a redacted PDF
- 🎨 **Redaction style selector** — choose between pixelated blur, solid black bar, or mosaic style
- 📋 **Audit log** — a detailed report of every region redacted, including type, coordinates, and confidence score
- 🖱️ **Draw-to-redact** — click and drag directly on the image instead of using sliders, once library compatibility is resolved
- 📦 **Batch processing** — upload multiple images at once and download all redacted versions as a ZIP
- 🌐 **Multi-language OCR** — support for regional Indian languages on ID cards

---

## 👨‍💻 Author

**Sakshang Singh**  
Semester Project — Privacy & Data Protection Tool

---

## 📄 License

This project is for educational purposes only.  
Do not use it to process documents you are not authorized to handle.
