# scanner/scanner_core.py
import cv2
import numpy as np
from PIL import Image, ImageEnhance
from scipy.spatial import distance as dist
import warnings

warnings.filterwarnings('ignore')

class DocumentScanner:
    """Document scanner for perspective correction and enhancement"""
    
    def __init__(self):
        self.debug = False
    
    def resize_image(self, image, width=None, height=None):
        """Resize image maintaining aspect ratio"""
        h, w = image.shape[:2]
        
        if width is None and height is None:
            return image
            
        if width is None:
            r = height / h
            dim = (int(w * r), height)
        else:
            r = width / w
            dim = (width, int(h * r))
            
        return cv2.resize(image, dim, interpolation=cv2.INTER_AREA)
    
    def edge_detection(self, image):
        """Detect edges in image"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Use Canny edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Dilate edges to close gaps
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)
        edges = cv2.erode(edges, kernel, iterations=1)
        
        return edges
    
    def find_document_contour(self, edged_image):
        """Find document contour in edged image"""
        contours, _ = cv2.findContours(
            edged_image.copy(), 
            cv2.RETR_LIST, 
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        if not contours:
            return None
        
        # Sort by area and get top 5
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
        
        for contour in contours:
            # Approximate contour
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
            
            # If we found a quadrilateral
            if len(approx) == 4:
                return approx
        
        return None
    
    def order_points(self, pts):
        """Order points: top-left, top-right, bottom-right, bottom-left"""
        rect = np.zeros((4, 2), dtype="float32")
        
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]  # top-left
        rect[2] = pts[np.argmax(s)]  # bottom-right
        
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]  # top-right
        rect[3] = pts[np.argmax(diff)]  # bottom-left
        
        return rect
    
    def four_point_transform(self, image, pts):
        """Apply perspective transform"""
        rect = self.order_points(pts)
        (tl, tr, br, bl) = rect
        
        # Calculate width
        widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
        widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
        maxWidth = max(int(widthA), int(widthB))
        
        # Calculate height
        heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
        heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
        maxHeight = max(int(heightA), int(heightB))
        
        # Destination points
        dst = np.array([
            [0, 0],
            [maxWidth - 1, 0],
            [maxWidth - 1, maxHeight - 1],
            [0, maxHeight - 1]
        ], dtype="float32")
        
        # Perspective transform
        M = cv2.getPerspectiveTransform(rect, dst)
        warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
        
        return warped
    
    def enhance_image(self, image, output_mode="binary", enhance=True):
        """Enhance scanned image"""
        if len(image.shape) == 3:
            pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        else:
            pil_image = Image.fromarray(image)
        
        if enhance:
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(pil_image)
            pil_image = enhancer.enhance(1.3)
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(pil_image)
            pil_image = enhancer.enhance(1.2)
        
        if output_mode == "color":
            return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR), pil_image
        
        # Convert to numpy for processing
        np_image = np.array(pil_image)
        
        if output_mode == "grayscale":
            if len(np_image.shape) == 3:
                gray = cv2.cvtColor(np_image, cv2.COLOR_RGB2GRAY)
            else:
                gray = np_image
            return gray, Image.fromarray(gray)
        
        # Binary mode (default)
        if len(np_image.shape) == 3:
            gray = cv2.cvtColor(np_image, cv2.COLOR_RGB2GRAY)
        else:
            gray = np_image
        
        # Adaptive threshold
        binary = cv2.adaptiveThreshold(gray, 255, 
                                      cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                      cv2.THRESH_BINARY, 11, 2)
        
        return binary, Image.fromarray(binary)
    
    def auto_correct_perspective(self, image):
        """Auto-correct perspective of document"""
        # Resize for processing
        ratio = image.shape[0] / 500.0
        orig = image.copy()
        resized = self.resize_image(image, height=500)
        
        # Find edges
        edges = self.edge_detection(resized)
        
        # Find contour
        contour = self.find_document_contour(edges)
        
        if contour is None:
            return orig  # Return original if no contour found
        
        # Apply transform
        warped_resized = self.four_point_transform(resized, contour.reshape(4, 2))
        
        # Transform original image
        contour_orig = contour.reshape(4, 2) * ratio
        warped_orig = self.four_point_transform(orig, contour_orig)
        
        return warped_orig
    
    def scan_document(self, image_path, output_mode="binary", enhance=True):
        """Scan document from file path"""
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Cannot read image: {image_path}")
        
        # Correct perspective
        corrected = self.auto_correct_perspective(image)
        
        # Enhance image
        numpy_result, pil_result = self.enhance_image(corrected, output_mode, enhance)
        
        return numpy_result, pil_result