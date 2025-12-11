# utils/text_export.py
import os
from datetime import datetime

def export_to_text(text_list, output_path, format="plain"):
    """Export text to file"""
    if not text_list:
        raise ValueError("No text to export")
    
    # Create directory if needed
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    
    # Format text
    if format == "markdown":
        content = format_as_markdown(text_list)
    else:
        content = format_as_plain(text_list)
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return output_path

def format_as_plain(text_list):
    """Format as plain text"""
    output = []
    output.append("=" * 60)
    output.append("SCANNED DOCUMENTS")
    output.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    output.append("=" * 60)
    output.append("")
    
    for i, text in enumerate(text_list, 1):
        output.append(f"=== Document {i} ===")
        output.append(text)
        output.append("\n")
    
    return "\n".join(output)

def format_as_markdown(text_list):
    """Format as Markdown"""
    output = []
    output.append("# Scanned Documents")
    output.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
    output.append("")
    
    for i, text in enumerate(text_list, 1):
        output.append(f"## Document {i}")
        output.append("")
        output.append(text)
        output.append("")
    
    return "\n".join(output)