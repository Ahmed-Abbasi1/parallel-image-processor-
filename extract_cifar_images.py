"""
CIFAR-10 Dataset Utility
Extracts images from CIFAR-10 pickle files and saves them as JPG for testing
"""

import pickle
import numpy as np
from PIL import Image
import os


def unpickle(file_path):
    """Load CIFAR-10 batch file"""
    with open(file_path, 'rb') as f:
        dict = pickle.load(f, encoding='bytes')
    return dict


def extract_sample_images(num_samples=10, output_dir='tests/test_images'):
    """
    Extract sample images from CIFAR-10 dataset
    
    Args:
        num_samples: Number of images to extract
        output_dir: Directory to save extracted images
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"\n{'='*60}")
    print("  CIFAR-10 Image Extractor")
    print(f"{'='*60}\n")
    
    # Load first data batch
    batch_file = os.path.join('cifar-10-batches-py', 'data_batch_1')
    
    if not os.path.exists(batch_file):
        print(f"✗ CIFAR-10 dataset not found at: {batch_file}")
        print("  Please download from: https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz")
        return
    
    print(f"✓ Loading CIFAR-10 batch: {batch_file}")
    
    # Load batch
    batch = unpickle(batch_file)
    
    # Get image data
    images = batch[b'data']  # 10000 x 3072 numpy array
    labels = batch[b'labels']  # List of 10000 numbers (0-9)
    filenames = batch[b'filenames']  # List of 10000 strings
    
    print(f"✓ Loaded {len(images)} images from batch")
    
    # Load label names
    meta_file = os.path.join('cifar-10-batches-py', 'batches.meta')
    meta = unpickle(meta_file)
    label_names = [name.decode('utf-8') for name in meta[b'label_names']]
    
    print(f"\nLabel categories: {', '.join(label_names)}")
    print(f"\nExtracting {num_samples} sample images...\n")
    
    # Extract and save sample images
    for i in range(min(num_samples, len(images))):
        # Reshape image data
        # CIFAR-10 format: 3072 values = 32x32 pixels x 3 channels (RGB)
        img_data = images[i]
        
        # Reshape to 3x32x32 (channel, height, width)
        img_data = img_data.reshape(3, 32, 32)
        
        # Transpose to 32x32x3 (height, width, channel) for PIL
        img_data = img_data.transpose(1, 2, 0)
        
        # Create PIL Image
        img = Image.fromarray(img_data)
        
        # Resize to larger size for better visibility (256x256)
        img_resized = img.resize((256, 256), Image.LANCZOS)
        
        # Get label info
        label_id = labels[i]
        label_name = label_names[label_id]
        original_filename = filenames[i].decode('utf-8')
        
        # Save image
        output_filename = f"sample_{i+1}_{label_name}.jpg"
        output_path = os.path.join(output_dir, output_filename)
        img_resized.save(output_path, 'JPEG', quality=95)
        
        print(f"  [{i+1:2d}] {output_filename:30s} (Label: {label_name:12s}) ✓")
    
    print(f"\n{'='*60}")
    print(f"✓ Extracted {num_samples} images to: {output_dir}")
    print(f"{'='*60}\n")
    print("You can now use these images for testing:")
    print(f"  Example: python src/client/client.py")
    print(f"           Enter path: {output_dir}/sample_1_airplane.jpg\n")


def show_dataset_info():
    """Display CIFAR-10 dataset information"""
    print(f"\n{'='*60}")
    print("  CIFAR-10 Dataset Information")
    print(f"{'='*60}\n")
    
    # Check if dataset exists
    dataset_dir = 'cifar-10-batches-py'
    
    if not os.path.exists(dataset_dir):
        print(f"✗ Dataset directory not found: {dataset_dir}")
        return
    
    # Load meta information
    meta_file = os.path.join(dataset_dir, 'batches.meta')
    meta = unpickle(meta_file)
    
    label_names = [name.decode('utf-8') for name in meta[b'label_names']]
    
    print("Dataset Details:")
    print(f"  • Image Size: 32x32 pixels")
    print(f"  • Color: RGB (3 channels)")
    print(f"  • Classes: {len(label_names)}")
    print(f"  • Labels: {', '.join(label_names)}")
    print(f"\nBatch Files:")
    
    # Check each batch
    total_images = 0
    for i in range(1, 6):
        batch_file = os.path.join(dataset_dir, f'data_batch_{i}')
        if os.path.exists(batch_file):
            batch = unpickle(batch_file)
            num_images = len(batch[b'data'])
            total_images += num_images
            print(f"  • data_batch_{i}: {num_images:,} images ✓")
    
    # Check test batch
    test_batch_file = os.path.join(dataset_dir, 'test_batch')
    if os.path.exists(test_batch_file):
        test_batch = unpickle(test_batch_file)
        test_images = len(test_batch[b'data'])
        print(f"  • test_batch: {test_images:,} images ✓")
        total_images += test_images
    
    print(f"\n  Total Images: {total_images:,}")
    print(f"\n{'='*60}\n")


if __name__ == "__main__":
    # Show dataset info
    show_dataset_info()
    
    # Extract sample images for testing
    extract_sample_images(num_samples=15, output_dir='tests/test_images')