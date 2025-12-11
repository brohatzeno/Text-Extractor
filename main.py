# main.py
import os
import sys
import tkinter as tk
from tkinter import messagebox

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def main():
    """Main entry point for the document scanner application"""
    try:
        # Ensure necessary directories exist
        os.makedirs("scanned_documents", exist_ok=True)
        os.makedirs("images", exist_ok=True)
        
        # Initialize main window
        root = tk.Tk()
        root.title("Document Scanner Pro")
        
        # Import here to avoid circular imports
        try:
            from gui.main_window import MainWindow
        except ImportError as e:
            messagebox.showerror("Import Error", 
                f"Cannot import required modules:\n{str(e)}\n\n"
                f"Please make sure you have installed all requirements:\n"
                f"pip install -r requirements.txt")
            return
        
        # Create main application window
        app = MainWindow(root)
        
        # Center window on screen
        window_width = 1200
        window_height = 700
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        center_x = int(screen_width/2 - window_width/2)
        center_y = int(screen_height/2 - window_height/2)
        root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
        
        # Make window resizable
        root.minsize(900, 600)
        
        # Start main loop
        root.mainloop()
        
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start application:\n{str(e)}")
        import traceback
        print(f"Error details:\n{traceback.format_exc()}")

if __name__ == "__main__":
    main()