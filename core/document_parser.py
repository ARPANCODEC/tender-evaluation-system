# core/document_parser.py
import pytesseract
import pdfplumber
from docx import Document
from PIL import Image
import cv2
import re
import numpy as np
import easyocr

class DocumentParser:
    def __init__(self):
        self.easyocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)
    
    def parse_document(self, file_path, file_type=None):
        """Parse document and extract text with confidence score"""
        if file_type is None:
            file_type = file_path.split('.')[-1].lower()
        
        if file_type == 'pdf':
            return self._parse_pdf(file_path)
        elif file_type == 'docx':
            return self._parse_word(file_path)
        elif file_type == 'txt':
            return self._parse_text(file_path)
        elif file_type in ['jpg', 'jpeg', 'png', 'tiff', 'bmp']:
            return self._parse_image(file_path)
        else:
            return None, 0, []
    
    def _parse_pdf(self, file_path):
        """Extract text from PDF (typed or scanned)"""
        full_text = []
        page_confidences = []
        pages_data = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    
                    if text and len(text.strip()) > 50:
                        full_text.append(text)
                        page_confidences.append(0.99)
                        pages_data.append({"page": page_num + 1, "text": text, "confidence": 0.99, "type": "digital"})
                    else:
                        img = page.to_image(resolution=200).original
                        ocr_text = self._ocr_with_easyocr(img)
                        confidence = self._calculate_text_confidence(ocr_text)
                        full_text.append(ocr_text)
                        page_confidences.append(confidence)
                        pages_data.append({"page": page_num + 1, "text": ocr_text, "confidence": confidence, "type": "scanned_ocr"})
        except Exception as e:
            print(f"PDF parsing error: {e}")
            return "", 0, []
        
        combined_text = "\n".join(full_text)
        avg_confidence = sum(page_confidences) / len(page_confidences) if page_confidences else 0
        return combined_text, avg_confidence, pages_data
    
    def _parse_word(self, file_path):
        """Extract text from Word document"""
        try:
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            confidence = 0.95
            pages_data = [{"page": 1, "text": text, "confidence": confidence, "type": "digital"}]
            return text, confidence, pages_data
        except Exception as e:
            print(f"Word parsing error: {e}")
            return "", 0, []
    
    def _parse_text(self, file_path):
        """Extract text from plain text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            confidence = 0.99
            pages_data = [{"page": 1, "text": text, "confidence": confidence, "type": "digital"}]
            return text, confidence, pages_data
        except Exception as e:
            print(f"Text parsing error: {e}")
            return "", 0, []
    
    def _parse_image(self, file_path):
        """OCR on image file (handles mobile photos)"""
        try:
            img = cv2.imread(file_path)
            if img is None:
                img = np.array(Image.open(file_path))
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
            _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
            
            result = self.easyocr_reader.readtext(thresh)
            text = " ".join([item[1] for item in result])
            confidence = sum([item[2] for item in result]) / len(result) if result else 0
            
            pages_data = [{"page": 1, "text": text, "confidence": confidence, "type": "image_ocr"}]
            return text, confidence, pages_data
        except Exception as e:
            print(f"Image OCR error: {e}")
            return "", 0, []
    
    def _ocr_with_easyocr(self, pil_image):
        """OCR using EasyOCR"""
        try:
            img = np.array(pil_image)
            result = self.easyocr_reader.readtext(img)
            return " ".join([item[1] for item in result])
        except Exception as e:
            print(f"OCR error: {e}")
            return ""
    
    def _calculate_text_confidence(self, text):
        """Calculate confidence based on text quality"""
        if not text or len(text) < 20:
            return 0.1
        
        numbers = len(re.findall(r'\d+', text))
        words = text.split()
        real_words = sum(1 for w in words if len(w) > 2 and (w.isalpha() or w.replace(',', '').replace('.', '').isdigit()))
        word_ratio = real_words / len(words) if words else 0
        
        if numbers > 5 and word_ratio > 0.7:
            return 0.9
        elif numbers > 2 and word_ratio > 0.5:
            return 0.7
        elif word_ratio > 0.4:
            return 0.5
        else:
            return 0.3