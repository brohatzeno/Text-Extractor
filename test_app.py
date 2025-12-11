# test_app.py
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all imports work"""
    print("Testing imports...")
    
    try:
        from scanner.scanner_core import DocumentScanner
        print("✓ DocumentScanner imported")
        
        scanner = DocumentScanner()
        print("✓ DocumentScanner instantiated")
        
        from utils.ocr_processor import OCRProcessor
        print("✓ OCRProcessor imported")
        
        ocr = OCRProcessor()
        print("✓ OCRProcessor instantiated")
        
        from utils.pdf_export import export_to_pdf
        print("✓ pdf_export imported")
        
        from utils.text_export import export_to_text
        print("✓ text_export imported")
        
        print("\n✅ All imports successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_imports()