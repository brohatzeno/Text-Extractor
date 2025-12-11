# Document Scanner Pro

A professional desktop application for scanning documents from images, correcting perspective, enhancing quality, and exporting to PDF or text.

## Features

- **Document Detection**: Automatically detects document boundaries in images
- **Perspective Correction**: Corrects skewed or angled document photos
- **Multiple Output Modes**: Binary (black & white), Grayscale, and Color
- **Image Enhancement**: Auto-enhancement for better readability
- **OCR Support**: Extract text from scanned documents (requires Tesseract)
- **Batch Processing**: Process multiple images at once
- **Export Options**: Export to PDF, text files, or individual images
- **User-Friendly GUI**: Intuitive interface with preview capabilities

## Installation

1. **Install Python** (3.7 or higher)

2. **Install Tesseract OCR** (for OCR features):
   - Windows: Download from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
   - macOS: `brew install tesseract`
   - Linux: `sudo apt-get install tesseract-ocr`

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt