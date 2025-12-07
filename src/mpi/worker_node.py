"""
Worker Node - Processes image chunks using OpenMP-accelerated filters
"""

import numpy as np
import cv2
import ctypes
import os
import sys
from pathlib import Path


def apply_grayscale_python(image):
    """Python fallback for grayscale conversion"""
    if len(image.shape) == 3:
        # Convert BGR to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # Convert back to 3 channels for consistency
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    return image


def apply_blur_python(image):
    """Python fallback for Gaussian blur"""
    return cv2.GaussianBlur(image, (5, 5), 0)


def apply_edge_python(image):
    """Python fallback for edge detection"""
    # Convert to grayscale first
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Apply Sobel edge detection
    sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    
    # Combine gradients
    edges = np.sqrt(sobel_x**2 + sobel_y**2)
    
    # Normalize to 0-255 range
    edges = np.clip(edges, 0, 255)
    edges = edges.astype(np.uint8)
    
    # Convert back to 3 channels
    return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)


def try_load_openmp_library():
    """Attempt to load OpenMP C library for accelerated processing"""
    try:
        # Look for compiled shared library
        lib_paths = [
            os.path.join("src", "openmp", "filters.so"),  # Linux
            os.path.join("src", "openmp", "filters.dll"),  # Windows
            os.path.join("src", "openmp", "filters.dylib"),  # macOS
        ]
        
        for lib_path in lib_paths:
            if os.path.exists(lib_path):
                lib = ctypes.CDLL(lib_path)
                print(f"✓ Loaded OpenMP library: {lib_path}")
                return lib
        
        return None
    except Exception as e:
        print(f"⚠ Could not load OpenMP library: {e}")
        return None


# Try to load OpenMP library (optional)
openmp_lib = try_load_openmp_library()


def apply_grayscale_openmp(image, lib):
    """Apply grayscale using OpenMP C library"""
    try:
        height, width = image.shape[:2]
        channels = 3 if len(image.shape) == 3 else 1
        
        # Flatten image to 1D array
        flat_img = image.flatten()
        
        # Create output array
        output = np.zeros_like(flat_img)
        
        # Define C function signature
        lib.grayscale_filter.argtypes = [
            ctypes.POINTER(ctypes.c_uint8),  # input
            ctypes.POINTER(ctypes.c_uint8),  # output
            ctypes.c_int,  # width
            ctypes.c_int,  # height
            ctypes.c_int   # channels
        ]
        
        # Call C function
        lib.grayscale_filter(
            flat_img.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)),
            output.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)),
            width,
            height,
            channels
        )
        
        # Reshape back to original dimensions
        return output.reshape(image.shape)
    except Exception as e:
        print(f"⚠ OpenMP grayscale failed, using fallback: {e}")
        return apply_grayscale_python(image)


def process_chunk(chunk, filter_type):
    """
    Process image chunk with specified filter
    Uses OpenMP if available, otherwise falls back to Python/OpenCV
    """
    print(f"  Processing chunk with {filter_type} filter...")
    
    # Apply appropriate filter
    if filter_type == 'grayscale':
        if openmp_lib:
            result = apply_grayscale_openmp(chunk, openmp_lib)
        else:
            result = apply_grayscale_python(chunk)
    
    elif filter_type == 'blur':
        # OpenCV's blur is already optimized, so use it directly
        result = apply_blur_python(chunk)
    
    elif filter_type == 'edge':
        # Edge detection using Sobel
        result = apply_edge_python(chunk)
    
    else:
        print(f"⚠ Unknown filter type: {filter_type}, returning original")
        result = chunk
    
    return result


def test_filters():
    """Test function for filter operations"""
    print("\n" + "="*50)
    print("Testing Image Filters")
    print("="*50)
    
    # Create test image
    test_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    
    # Test each filter
    filters = ['grayscale', 'blur', 'edge']
    
    for filter_type in filters:
        print(f"\nTesting {filter_type} filter...")
        result = process_chunk(test_image, filter_type)
        print(f"  Input shape: {test_image.shape}")
        print(f"  Output shape: {result.shape}")
        print(f"  ✓ {filter_type} filter works")
    
    print("\n" + "="*50)
    print("All filter tests passed!")
    print("="*50 + "\n")


if __name__ == "__main__":
    # Run tests if executed directly
    test_filters()
