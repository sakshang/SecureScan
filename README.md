# 🛡️ SecureScan

SecureScan is an application that automatically detects and redacts personal identifiers, such as Aadhaar and PAN card numbers, from pictures of identification cards. This software also provides a feature to manually redact any sensitive areas from other documents.

All of this is done **using local computation only**, without uploading any data to the servers.

---

## 📸 Features

- 🔍 **Auto-detection** of Aadhaar number (12 digits) and PAN number (AA-AAA-9999-A pattern) through OCR process
- 🔁 **3-Step OCR Process** – uses Tesseract OCR engine three times in different modes for detecting Aadhaar/PAN numbers from different parts of the card i.e. Header section, Body, Footer Section
- 🎛️ **Manual Mode Redact** – slide the cursor around to apply redacting boxes on any part which was not detected by the AI algorithm
- 🖼️ **Compare Before & After slider** – allows comparison between original and redacted images
- 📊 **Pattern detection stats** – displays detection statistics for Aadhaar/PAN numbers detected
- ⬇️ **Redact and download** – download redacted image as PNG file
- 🔒 **Completely Local** – 100% processing done locally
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

- **Auto-detection applies to Aadhaar and PAN numbers only** – all other documents like passport, driving license, voter card, etc. need to be detected and redacted manually using the Manual Redact tab
- Accuracy of auto-detection largely depends on the quality of the image – poor-quality or blurred images may not be detected accurately
- High contrast images work best with Tesseract OCR engine
- The path used by Tesseract in `secure_scan.py` has been fixed for Windows; change it according to your system (Mac/Linux). All you need is `tesseract`.

---

## 🔮 Future Updates

- 🪪 **Advanced detection of additional document types** — Driver's License, Passport, Voter ID (EPIC), and bank account number via advanced regex pattern matching
- 📄 **Support for PDF files** — auto-redaction and export of multi-page scanned PDF into a redacted PDF file
- 🎨 **Choice of redaction style** — Pixelation, black box, and mosaic styles available
- 📋 **Log of every redacted area** — a report documenting each redacted area along with its type, location, and confidence percentage
- 🖱️ **Click & Drag Redaction** — Click on the document to mark areas to be redacted without sliders, as soon as the problem with the library gets fixed
- 📦 **Bulk Upload & Download** — Upload multiple files together and download the redacted images in a single ZIP
- 🌐 **Multilingual OCR** — OCR in regional Indian languages for ID cards

---

## 👨‍💻 Author

**Sakshang Singh**  
*Privacy & Data Protection Tool*

---

## 📄 License

This project is for educational purposes only.  
You must not use it for processing unauthorized files.
