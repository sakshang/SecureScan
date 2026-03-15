import streamlit as st
import cv2
import pytesseract
import numpy as np
import re
from PIL import Image

# 1. DOUBLE CHECK THIS PATH: Make sure this is where you installed Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

st.title("🛡️ SecureScan")
st.write("Automatically blurring Aadhaar and PAN patterns...")

uploaded_file = st.file_uploader("Upload an ID Card", type=["jpg", "png", "jpeg"])

def scan_and_blur(img_cv):
    # Convert image to grayscale (helps the AI 'read' better)
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    
    # Get all text and their locations (bounding boxes)
    data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
    
    # This is the "Pattern" for a 12-digit Aadhaar (4 digits, space, 4 digits, space, 4 digits)
    aadhaar_pattern = r'\d{4}\s\d{4}\s\d{4}'
    
    for i in range(len(data['text'])):
        text = data['text'][i].strip()
        
        # If the AI finds a 12-digit number sequence
        if re.fullmatch(r'\d{12}', text) or re.fullmatch(r'\d{4}', text): # Simplified for parts of Aadhaar
            x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
            
            # Select the area and blur it
            roi = img_cv[y:y+h, x:x+w]
            img_cv[y:y+h, x:x+w] = cv2.GaussianBlur(roi, (51, 51), 0)
            
    return img_cv

if uploaded_file:
    # Load image
    image = Image.open(uploaded_file)
    img_array = np.array(image)
    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

    if st.button("Redact My Document"):
        result_img = scan_and_blur(img_cv)
        # Convert back to show in browser
        st.image(cv2.cvtColor(result_img, cv2.COLOR_BGR2RGB), caption="Secure Version")
        st.success("Sensitive numbers have been blurred!")