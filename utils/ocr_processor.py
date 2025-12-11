# utils/ocr_processor.py
import cv2
import numpy as np

class OCRProcessor:
    """Simple OCR processor (placeholder if Tesseract not available)"""
    
    def __init__(self):
        self.available = False
        try:
            import pytesseract
            self.available = True
            self.pytesseract = pytesseract
        except ImportError:
            print("⚠ Tesseract not found. OCR may not work properly.")
            print("  Please install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki")
            print("  Then install pytesseract: pip install pytesseract")
    
    def process_image(self, image):
        """Process image with OCR"""
        if not self.available:
            return "OCR not available. Install Tesseract OCR and pytesseract."
        
        try:
            # Convert to PIL image if needed
            if isinstance(image, np.ndarray):
                if len(image.shape) == 3:
                    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                from PIL import Image
                image = Image.fromarray(image)
            
            # Perform OCR
            text = self.pytesseract.image_to_string(image)
            return text.strip() if text else "No text detected"
        except Exception as e:
            return f"OCR Error: {str(e)}"