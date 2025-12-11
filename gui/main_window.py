# gui/main_window.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from PIL import Image, ImageTk
import cv2
import numpy as np
from datetime import datetime
import threading
import fitz  # PyMuPDF for PDF text extraction
import io

# Import scanner components
from scanner.scanner_core import DocumentScanner
from utils.ocr_processor import OCRProcessor
from utils.pdf_export import export_to_pdf
from utils.text_export import export_to_text

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Document Scanner Pro")
        
        # Initialize scanner and OCR processor
        self.scanner = DocumentScanner()
        self.ocr_processor = OCRProcessor()
        
        # Store scanned images and their paths
        self.scanned_images = []  # List of PIL images
        self.image_paths = []     # List of file paths
        self.text_documents = []  # List of text content
        self.current_image = None
        self.current_preview = None
        
        # Setup UI
        self.setup_ui()
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        """Setup the main user interface"""
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="Document Scanner & Text Extractor", 
            font=("Arial", 20, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))
        
        # Create left panel for controls
        control_frame = ttk.LabelFrame(main_frame, text="Document Input", padding="10")
        control_frame.grid(row=1, column=0, sticky=(tk.N, tk.S), padx=(0, 10))
        
        # Create center panel for image preview
        preview_frame = ttk.LabelFrame(main_frame, text="Preview", padding="10")
        preview_frame.grid(row=1, column=1, sticky=(tk.N, tk.S, tk.E, tk.W), padx=10)
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        
        # Create right panel for scanned documents list
        list_frame = ttk.LabelFrame(main_frame, text="Document List", padding="10")
        list_frame.grid(row=1, column=2, sticky=(tk.N, tk.S), padx=(10, 0))
        
        # === Control Panel Widgets ===
        
        # File Import Section
        import_label = ttk.Label(control_frame, text="Import Documents:", font=("Arial", 10, "bold"))
        import_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        # Import buttons frame
        import_buttons = ttk.Frame(control_frame)
        import_buttons.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Button(
            import_buttons,
            text="Import Images",
            command=self.import_images,
            width=15
        ).pack(side=tk.LEFT, padx=2, pady=2)
        
        ttk.Button(
            import_buttons,
            text="Import PDF",
            command=self.import_pdf,
            width=15
        ).pack(side=tk.LEFT, padx=2, pady=2)
        
        ttk.Button(
            import_buttons,
            text="Import Text Files",
            command=self.import_text_files,
            width=15
        ).pack(side=tk.LEFT, padx=2, pady=2)
        
        # Scan Options Section
        options_label = ttk.Label(control_frame, text="Scan Options:", font=("Arial", 10, "bold"))
        options_label.grid(row=2, column=0, sticky=tk.W, pady=(10, 5))
        
        # File Selection
        file_label = ttk.Label(control_frame, text="Select Image to Scan:")
        file_label.grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        
        self.file_path_var = tk.StringVar()
        file_frame = ttk.Frame(control_frame)
        file_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(
            file_frame, 
            text="Browse", 
            command=self.browse_file,
            width=10
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, width=20)
        self.file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Output Mode Selection
        mode_label = ttk.Label(control_frame, text="Output Mode:")
        mode_label.grid(row=5, column=0, sticky=tk.W, pady=(5, 5))
        
        self.mode_var = tk.StringVar(value="binary")
        modes = ["binary", "grayscale", "color"]
        for i, mode in enumerate(modes):
            ttk.Radiobutton(
                control_frame,
                text=mode.capitalize(),
                variable=self.mode_var,
                value=mode
            ).grid(row=6+i, column=0, sticky=tk.W, pady=2)
        
        # Processing Options
        process_label = ttk.Label(control_frame, text="Processing Options:", font=("Arial", 10, "bold"))
        process_label.grid(row=9, column=0, sticky=tk.W, pady=(15, 5))
        
        self.enhance_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            control_frame,
            text="Auto-enhance images",
            variable=self.enhance_var
        ).grid(row=10, column=0, sticky=tk.W, pady=2)
        
        self.ocr_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            control_frame,
            text="Extract text from images (OCR)",
            variable=self.ocr_var
        ).grid(row=11, column=0, sticky=tk.W, pady=2)
        
        # Action Buttons
        action_frame = ttk.Frame(control_frame)
        action_frame.grid(row=12, column=0, sticky=(tk.W, tk.E), pady=(20, 0))
        
        self.scan_button = ttk.Button(
            action_frame,
            text="Scan Document",
            command=self.scan_document,
            width=15
        )
        self.scan_button.pack(pady=5)
        
        ttk.Button(
            action_frame,
            text="Clear All",
            command=self.clear_all,
            width=15
        ).pack(pady=5)
        
        # === Preview Panel ===
        
        # Image display canvas
        self.preview_canvas = tk.Canvas(
            preview_frame,
            bg="white",
            highlightthickness=1,
            highlightbackground="gray"
        )
        self.preview_canvas.grid(row=0, column=0, sticky=(tk.N, tk.S, tk.E, tk.W))
        
        # Preview label (when no image)
        self.preview_label = ttk.Label(
            preview_frame,
            text="No preview available\n\nSelect or scan a document",
            foreground="gray",
            justify=tk.CENTER
        )
        self.preview_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Preview controls
        preview_controls = ttk.Frame(preview_frame)
        preview_controls.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Button(
            preview_controls,
            text="Zoom In",
            command=lambda: self.zoom_image(1.2)
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            preview_controls,
            text="Zoom Out",
            command=lambda: self.zoom_image(0.8)
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            preview_controls,
            text="Rotate",
            command=self.rotate_image
        ).pack(side=tk.LEFT, padx=2)
        
        self.zoom_level = 1.0
        
        # === Document List Panel ===
        
        # Listbox for documents
        self.listbox_frame = ttk.Frame(list_frame)
        self.listbox_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(self.listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.document_listbox = tk.Listbox(
            self.listbox_frame,
            yscrollcommand=scrollbar.set,
            selectmode=tk.EXTENDED,
            height=15
        )
        self.document_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.document_listbox.yview)
        
        # Bind listbox selection
        self.document_listbox.bind('<<ListboxSelect>>', self.on_document_select)
        
        # List controls
        list_controls = ttk.Frame(list_frame)
        list_controls.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(
            list_controls,
            text="Remove Selected",
            command=self.remove_selected,
            width=15
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            list_controls,
            text="View Text",
            command=self.view_text,
            width=15
        ).pack(side=tk.LEFT, padx=2)
        
        # Export Section
        export_frame = ttk.LabelFrame(list_frame, text="Export Options", padding="10")
        export_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(
            export_frame,
            text="Export All to PDF",
            command=self.export_all_to_pdf,
            width=20
        ).pack(pady=5)
        
        ttk.Button(
            export_frame,
            text="Export Images to PDF",
            command=self.export_images_to_pdf,
            width=20
        ).pack(pady=5)
        
        ttk.Button(
            export_frame,
            text="Export Text Only",
            command=self.export_text_only,
            width=20
        ).pack(pady=5)
        
        ttk.Button(
            export_frame,
            text="Save All Images",
            command=self.save_all_images,
            width=20
        ).pack(pady=5)
        
        # Status Bar
        self.status_var = tk.StringVar(value="Ready - Import or scan documents")
        status_bar = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(5, 5)
        )
        status_bar.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def import_images(self):
        """Import multiple image files"""
        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.gif"),
            ("All files", "*.*")
        ]
        
        filenames = filedialog.askopenfilenames(
            title="Select Image Files",
            filetypes=filetypes
        )
        
        if filenames:
            for file_path in filenames:
                self.add_image_file(file_path)
    
    def import_pdf(self):
        """Import PDF and extract text/images"""
        filetypes = [("PDF files", "*.pdf"), ("All files", "*.*")]
        
        filename = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=filetypes
        )
        
        if filename:
            try:
                self.status_var.set(f"Processing PDF: {os.path.basename(filename)}...")
                
                # Extract text from PDF
                text_content = self.extract_text_from_pdf(filename)
                self.text_documents.append(text_content)
                
                # Extract images from PDF
                images = self.extract_images_from_pdf(filename)
                for i, img in enumerate(images):
                    self.scanned_images.append(img)
                    display_name = f"{os.path.basename(filename)}_page{i+1}"
                    self.document_listbox.insert(tk.END, f"📄 {display_name}")
                
                self.status_var.set(f"Imported PDF: {os.path.basename(filename)}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to process PDF:\n{str(e)}")
    
    def import_text_files(self):
        """Import text files"""
        filetypes = [
            ("Text files", "*.txt *.doc *.docx *.rtf"),
            ("All files", "*.*")
        ]
        
        filenames = filedialog.askopenfilenames(
            title="Select Text Files",
            filetypes=filetypes
        )
        
        if filenames:
            for filename in filenames:
                try:
                    with open(filename, 'r', encoding='utf-8') as f:
                        text_content = f.read()
                    
                    self.text_documents.append(text_content)
                    display_name = os.path.basename(filename)
                    self.document_listbox.insert(tk.END, f"📝 {display_name}")
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to read {filename}:\n{str(e)}")
    
    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF using PyMuPDF"""
        try:
            
            doc = fitz.open(pdf_path)
            text = ""
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text += page.get_text()
            
            doc.close()
            return text
            
        except ImportError:
            # Fallback if PyMuPDF not installed
            return f"[PDF text extraction requires PyMuPDF. Install with: pip install PyMuPDF]\nFile: {pdf_path}"
    
    def extract_images_from_pdf(self, pdf_path):
        """Extract images from PDF"""
        images = []
        try:
            
            doc = fitz.open(pdf_path)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                image_list = page.get_images(full=True)
                
                for img_index, img in enumerate(image_list):
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    
                    # Convert to PIL Image
                    image = Image.open(io.BytesIO(image_bytes))
                    images.append(image)
            
            doc.close()
            
        except Exception as e:
            print(f"Warning: Could not extract images from PDF: {e}")
        
        return images
    
    def browse_file(self):
        """Browse for a single image file"""
        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select Document Image",
            filetypes=filetypes
        )
        
        if filename:
            self.file_path_var.set(filename)
    
    def add_image_file(self, file_path):
        """Add image file directly without scanning"""
        try:
            image = Image.open(file_path)
            self.scanned_images.append(image)
            self.image_paths.append(file_path)
            
            display_name = os.path.basename(file_path)
            self.document_listbox.insert(tk.END, f"🖼️ {display_name}")
            
            # Select the new item
            self.document_listbox.selection_clear(0, tk.END)
            self.document_listbox.selection_set(tk.END)
            self.document_listbox.see(tk.END)
            self.display_image(image)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
    
    def scan_document(self):
        """Scan document from file (with perspective correction)"""
        file_path = self.file_path_var.get()
        if not file_path or not os.path.exists(file_path):
            messagebox.showwarning("Warning", "Please select a valid image file")
            return
        
        self.process_file(file_path)
    
    def process_file(self, file_path):
        """Process a file with document scanning"""
        def process():
            try:
                self.status_var.set(f"Processing {os.path.basename(file_path)}...")
                self.scan_button.config(state=tk.DISABLED)
                
                # Scan the document
                numpy_img, pil_img = self.scanner.scan_document(
                    file_path,
                    output_mode=self.mode_var.get(),
                    enhance=self.enhance_var.get()
                )
                
                # Perform OCR if enabled
                ocr_text = ""
                if self.ocr_var.get():
                    ocr_text = self.ocr_processor.process_image(numpy_img)
                    if ocr_text and not ocr_text.startswith("OCR Error"):
                        self.text_documents.append(ocr_text)
                
                # Add to collections
                self.scanned_images.append(pil_img)
                self.image_paths.append(file_path)
                
                # Update listbox
                filename = os.path.basename(file_path)
                timestamp = datetime.now().strftime("%H:%M")
                display_text = f"📄 {filename} ({timestamp})"
                if ocr_text and not ocr_text.startswith("OCR Error"):
                    display_text += " [OCR]"
                
                self.document_listbox.insert(tk.END, display_text)
                
                # Select and display
                self.document_listbox.selection_clear(0, tk.END)
                self.document_listbox.selection_set(tk.END)
                self.document_listbox.see(tk.END)
                self.display_image(pil_img)
                
                self.status_var.set(f"Processed {filename}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to process document:\n{str(e)}")
                self.status_var.set("Error processing document")
            finally:
                self.scan_button.config(state=tk.NORMAL)
        
        # Run in thread
        thread = threading.Thread(target=process)
        thread.daemon = True
        thread.start()
    
    def clear_all(self):
        """Clear all documents"""
        if messagebox.askyesno("Confirm", "Clear all documents?"):
            self.scanned_images.clear()
            self.image_paths.clear()
            self.text_documents.clear()
            self.document_listbox.delete(0, tk.END)
            self.clear_preview()
            self.status_var.set("All documents cleared")
    
    def remove_selected(self):
        """Remove selected documents"""
        selections = self.document_listbox.curselection()
        if not selections:
            return
        
        # Remove in reverse order
        for index in reversed(selections):
            self.document_listbox.delete(index)
            if index < len(self.scanned_images):
                self.scanned_images.pop(index)
            if index < len(self.image_paths):
                self.image_paths.pop(index)
            if index < len(self.text_documents):
                self.text_documents.pop(index)
        
        self.status_var.set(f"Removed {len(selections)} document(s)")
    
    def on_document_select(self, event):
        """Handle document selection"""
        selections = self.document_listbox.curselection()
        if selections:
            index = selections[0]
            if index < len(self.scanned_images):
                self.display_image(self.scanned_images[index])
            else:
                self.clear_preview()
                self.preview_label.config(text="Text Document Selected\n\nUse 'View Text' to see content")
    
    def view_text(self):
        """View text of selected document"""
        selections = self.document_listbox.curselection()
        if not selections:
            return
        
        index = selections[0]
        if index < len(self.text_documents):
            text = self.text_documents[index]
            self.show_text_window(text, f"Document {index+1}")
        else:
            messagebox.showinfo("Info", "No text content available for this document")
    
    def show_text_window(self, text, title):
        """Show text in a new window"""
        text_window = tk.Toplevel(self.root)
        text_window.title(f"Text Content - {title}")
        text_window.geometry("600x400")
        
        # Text widget with scrollbar
        text_frame = ttk.Frame(text_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget = tk.Text(
            text_frame,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            font=("Courier", 10)
        )
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Insert text
        text_widget.insert(1.0, text)
        text_widget.config(state=tk.DISABLED)  # Read-only
        
        # Copy button
        button_frame = ttk.Frame(text_window)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Copy to Clipboard",
            command=lambda: self.copy_to_clipboard(text)
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Close",
            command=text_window.destroy
        ).pack(side=tk.RIGHT, padx=5)
    
    def copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Copied", "Text copied to clipboard")
    
    def display_image(self, pil_image):
        """Display PIL image in preview"""
        self.current_image = pil_image
        
        # Clear canvas
        self.preview_canvas.delete("all")
        self.preview_label.place_forget()
        
        # Calculate display size
        canvas_width = self.preview_canvas.winfo_width()
        canvas_height = self.preview_canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width = 400
            canvas_height = 500
        
        # Resize image
        img_width, img_height = pil_image.size
        scale = min(canvas_width/img_width, canvas_height/img_height) * self.zoom_level
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        resized_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Convert to PhotoImage
        self.current_preview = ImageTk.PhotoImage(resized_image)
        
        # Center image
        x = (canvas_width - new_width) // 2
        y = (canvas_height - new_height) // 2
        
        self.preview_canvas.create_image(x, y, anchor=tk.NW, image=self.current_preview)
    
    def clear_preview(self):
        """Clear preview"""
        self.preview_canvas.delete("all")
        self.current_image = None
        self.current_preview = None
        self.preview_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def zoom_image(self, factor):
        """Zoom image"""
        if self.current_image:
            self.zoom_level *= factor
            self.zoom_level = max(0.1, min(5.0, self.zoom_level))
            self.display_image(self.current_image)
    
    def rotate_image(self):
        """Rotate image"""
        if self.current_image:
            rotated = self.current_image.rotate(90, expand=True)
            self.current_image = rotated
            self.display_image(rotated)
    
    def export_all_to_pdf(self):
        """Export all documents to PDF (images + text)"""
        if not self.scanned_images and not self.text_documents:
            messagebox.showwarning("Warning", "No documents to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"documents_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if filename:
            try:
                # Create combined PDF with images and text
                self.create_combined_pdf(filename)
                self.status_var.set(f"Exported to {os.path.basename(filename)}")
                messagebox.showinfo("Success", f"PDF exported successfully!\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export PDF:\n{str(e)}")
    
    def export_images_to_pdf(self):
        """Export only images to PDF"""
        if not self.scanned_images:
            messagebox.showwarning("Warning", "No images to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"images_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if filename:
            try:
                export_to_pdf(self.scanned_images, filename, title="Scanned Images")
                self.status_var.set(f"Images PDF exported")
                messagebox.showinfo("Success", f"PDF exported successfully!\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export PDF:\n{str(e)}")
    
    def export_text_only(self):
        """Export only text documents"""
        if not self.text_documents:
            messagebox.showwarning("Warning", "No text documents to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("PDF files", "*.pdf")],
            initialfile=f"text_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if filename:
            try:
                if filename.lower().endswith('.pdf'):
                    # Create PDF with text
                    self.create_text_pdf(filename)
                else:
                    # Create text file
                    export_to_text(self.text_documents, filename)
                
                self.status_var.set(f"Text exported to {os.path.basename(filename)}")
                messagebox.showinfo("Success", f"Text exported successfully!\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export text:\n{str(e)}")
    
    def save_all_images(self):
        """Save all images as individual files"""
        if not self.scanned_images:
            messagebox.showwarning("Warning", "No images to save")
            return
        
        folder = filedialog.askdirectory(
            title="Select folder to save images",
            initialdir="scanned_documents"
        )
        
        if folder:
            try:
                for i, pil_img in enumerate(self.scanned_images):
                    filename = os.path.join(folder, f"image_{i+1:03d}.png")
                    pil_img.save(filename, "PNG", dpi=(300, 300))
                
                self.status_var.set(f"Saved {len(self.scanned_images)} images")
                messagebox.showinfo("Success", f"Images saved to:\n{folder}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save images:\n{str(e)}")
    
    def create_combined_pdf(self, output_path):
        """Create PDF with images and text"""
        # Simple implementation - you can enhance this
        # For now, just save images as PDF
        if self.scanned_images:
            export_to_pdf(self.scanned_images, output_path, title="Combined Documents")
    
    def create_text_pdf(self, output_path):
        """Create PDF from text documents"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Paragraph
            from reportlab.lib.units import inch
            
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Add each text document
            for i, text in enumerate(self.text_documents, 1):
                story.append(Paragraph(f"<b>Document {i}</b>", styles['Heading2']))
                # Split text into paragraphs
                paragraphs = text.split('\n')
                for para in paragraphs:
                    if para.strip():
                        story.append(Paragraph(para, styles['Normal']))
                story.append(Paragraph("<br/><br/>", styles['Normal']))
            
            doc.build(story)
            
        except ImportError:
            # Fallback if reportlab not installed
            messagebox.showwarning("Warning", 
                "PDF text export requires ReportLab.\n"
                "Install with: pip install reportlab\n"
                "For now, exporting as text file instead.")
            
            # Change extension to .txt
            txt_path = output_path.replace('.pdf', '.txt')
            export_to_text(self.text_documents, txt_path)
    
    def on_closing(self):
        """Handle window closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit the application?"):
            self.root.destroy()