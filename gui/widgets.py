# gui/widgets.py
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

class ToolTip:
    """Simple tooltip for widgets"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        widget.bind("<Enter>", self.show_tip)
        widget.bind("<Leave>", self.hide_tip)
    
    def show_tip(self, event=None):
        """Show tooltip"""
        if self.tooltip or not self.text:
            return
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        
        label = ttk.Label(self.tooltip, text=self.text, 
                         background="#ffffe0", relief="solid", 
                         borderwidth=1, padding=(5, 2))
        label.pack()
    
    def hide_tip(self, event=None):
        """Hide tooltip"""
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

class ImageCanvas(tk.Canvas):
    """Canvas for displaying images"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.image = None
        self.photo_image = None
        self.scale = 1.0
    
    def display_image(self, pil_image):
        """Display PIL image"""
        self.image = pil_image
        self.update_display()
    
    def update_display(self):
        """Update displayed image"""
        if self.image:
            width = self.winfo_width() or 400
            height = self.winfo_height() or 500
            
            img_width, img_height = self.image.size
            scale = min(width/img_width, height/img_height) * self.scale
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            
            resized = self.image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.photo_image = ImageTk.PhotoImage(resized)
            
            self.delete("all")
            self.create_image(width//2, height//2, anchor=tk.CENTER, image=self.photo_image)