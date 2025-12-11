# utils/pdf_export.py
import os
from PIL import Image
from datetime import datetime

def export_to_pdf(pil_images, output_path, title="Scanned Documents", metadata=None):
    """
    Export PIL images to PDF with metadata
    """
    if not pil_images:
        raise ValueError("No images to export")
    
    # Prepare images
    pdf_images = []
    for img in pil_images:
        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            bg.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
            pdf_images.append(bg)
        elif img.mode != "RGB":
            pdf_images.append(img.convert("RGB"))
        else:
            pdf_images.append(img)
    
    # Create directory
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    
    # Prepare metadata
    if metadata is None:
        metadata = {}
    
    metadata["Title"] = title
    metadata["Author"] = "Document Scanner Pro"
    metadata["Subject"] = "Scanned Documents"
    metadata["Creator"] = "Document Scanner Pro v1.0"
    metadata["CreationDate"] = datetime.now()
    
    # Save PDF
    first_image, remaining_images = pdf_images[0], pdf_images[1:]
    first_image.save(
        output_path,
        "PDF",
        resolution=300.0,
        save_all=True,
        append_images=remaining_images,
        **metadata
    )
    
    return output_path

def create_text_pdf(text_list, output_path, title="Text Documents"):
    """
    Create PDF from text list using ReportLab
    Requires: pip install reportlab
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        import os
        
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        for i, text in enumerate(text_list, 1):
            story.append(Paragraph(f"<b>Document {i}</b>", styles['Heading2']))
            paragraphs = text.split('\n')
            for para in paragraphs:
                if para.strip():
                    story.append(Paragraph(para, styles['Normal']))
            story.append(Paragraph("<br/><br/>", styles['Normal']))
        
        doc.build(story)
        return output_path
        
    except ImportError:
        raise ImportError("ReportLab required for text PDF creation. Install with: pip install reportlab")