import cv2
import numpy as np

def cartoonify(image, edge_preset=5, color_preset=8, blur_preset=5):
    """Convert image to cartoon style with enhanced effects"""
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Apply median blur to reduce noise
    gray = cv2.medianBlur(gray, 7)
    
    # Detect edges with adaptive threshold
    edges = cv2.adaptiveThreshold(gray, 255,
                                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY,
                                blockSize=edge_preset*2+9,
                                C=edge_preset+2)
    
    # Apply bilateral filter for color smoothing
    for _ in range(2):  # Apply twice for better smoothing
        color = cv2.bilateralFilter(image, blur_preset*2+5, 150, 150)
    
    # Enhanced color quantization
    data = np.float32(color).reshape((-1, 3))
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.001)
    _, labels, palette = cv2.kmeans(data, color_preset, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    quantized = palette[labels.flatten()].reshape(color.shape)
    
    # Combine edges with quantized image
    cartoon = cv2.bitwise_and(quantized, quantized, mask=edges)
    
    # Add slight sharpening
    kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
    cartoon = cv2.filter2D(cartoon, -1, kernel)
    
    return cartoon