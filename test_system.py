"""
System Test Script
Tests all components of the Parallel Image Processing System
"""

import os
import sys
import subprocess

print("\n" + "="*70)
print("  PARALLEL IMAGE PROCESSING SYSTEM - DIAGNOSTIC TEST")
print("="*70 + "\n")

# Test 1: Check Python packages
print("Test 1: Checking Python packages...")
required_packages = ['mpi4py', 'numpy', 'cv2', 'PIL']
all_packages_ok = True

for package in required_packages:
    try:
        if package == 'cv2':
            import cv2
            print(f"  ✓ opencv-python: {cv2.__version__}")
        elif package == 'PIL':
            import PIL
            print(f"  ✓ Pillow: {PIL.__version__}")
        elif package == 'mpi4py':
            import mpi4py
            print(f"  ✓ mpi4py: {mpi4py.__version__}")
        elif package == 'numpy':
            import numpy
            print(f"  ✓ numpy: {numpy.__version__}")
    except ImportError as e:
        print(f"  ✗ {package}: NOT INSTALLED")
        all_packages_ok = False

if not all_packages_ok:
    print("\n✗ Some packages are missing. Run: pip install -r requirements.txt")
    sys.exit(1)

print("\n✓ All required packages are installed\n")

# Test 2: Check MPI
print("Test 2: Checking MPI installation...")
try:
    result = subprocess.run(
        ["mpiexec", "--version"],
        capture_output=True,
        text=True,
        timeout=5
    )
    if result.returncode == 0:
        print(f"  ✓ MPI is installed")
        print(f"    {result.stdout.strip().split(chr(10))[0]}")
    else:
        print("  ✗ MPI command failed")
        sys.exit(1)
except FileNotFoundError:
    print("  ✗ mpiexec not found. Please install Microsoft MPI or MPICH")
    sys.exit(1)
except Exception as e:
    print(f"  ✗ Error checking MPI: {e}")
    sys.exit(1)

print()

# Test 3: Check test images
print("Test 3: Checking test images...")
test_image_dir = "tests/test_images"
if os.path.exists(test_image_dir):
    images = [f for f in os.listdir(test_image_dir) if f.endswith(('.jpg', '.png'))]
    if images:
        print(f"  ✓ Found {len(images)} test images")
        for img in images[:3]:
            print(f"    • {img}")
        if len(images) > 3:
            print(f"    ... and {len(images)-3} more")
    else:
        print(f"  ⚠ No images in {test_image_dir}")
        print(f"    Run: python extract_cifar_images.py")
else:
    print(f"  ✗ Directory not found: {test_image_dir}")

print()

# Test 4: Check directory structure
print("Test 4: Checking project structure...")
required_files = [
    "src/client/client.py",
    "src/server/server.py",
    "src/mpi/mpi_manager.py",
    "src/mpi/worker_node.py"
]

all_files_ok = True
for file_path in required_files:
    if os.path.exists(file_path):
        print(f"  ✓ {file_path}")
    else:
        print(f"  ✗ {file_path} - MISSING")
        all_files_ok = False

if not all_files_ok:
    print("\n✗ Some required files are missing")
    sys.exit(1)

print()

# Test 5: Test filters directly
print("Test 5: Testing image filters...")
try:
    from src.mpi.worker_node import apply_grayscale_python, apply_blur_python, apply_edge_python
    import numpy as np
    
    test_img = np.random.randint(0, 255, (50, 50, 3), dtype=np.uint8)
    
    # Test grayscale
    result = apply_grayscale_python(test_img)
    print(f"  ✓ Grayscale filter works")
    
    # Test blur
    result = apply_blur_python(test_img)
    print(f"  ✓ Blur filter works")
    
    # Test edge
    result = apply_edge_python(test_img)
    print(f"  ✓ Edge detection filter works")
    
except Exception as e:
    print(f"  ✗ Filter test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()

# Test 6: Test MPI with actual image
print("Test 6: Testing MPI processing...")
if os.path.exists("tests/test_images") and any(f.endswith('.jpg') for f in os.listdir("tests/test_images")):
    test_images = [f for f in os.listdir("tests/test_images") if f.endswith('.jpg')]
    if test_images:
        test_image_path = os.path.join("tests/test_images", test_images[0])
        output_path = "results/output_images/diagnostic_test.jpg"
        
        # Create output directory
        os.makedirs("results/output_images", exist_ok=True)
        
        cmd = [
            "mpiexec",
            "-n", "4",
            sys.executable,
            "src/mpi/mpi_manager.py",
            test_image_path,
            output_path,
            "grayscale"
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0 and os.path.exists(output_path):
                print(f"  ✓ MPI processing successful")
                print(f"    Input:  {test_image_path}")
                print(f"    Output: {output_path}")
            else:
                print(f"  ✗ MPI processing failed")
                if result.stdout:
                    print(f"    stdout: {result.stdout[:200]}")
                if result.stderr:
                    print(f"    stderr: {result.stderr[:200]}")
        except subprocess.TimeoutExpired:
            print(f"  ✗ MPI processing timed out")
        except Exception as e:
            print(f"  ✗ MPI test error: {e}")
else:
    print("  ⚠ No test images available, skipping MPI test")

print()

# Test 7: Check OpenMP library (optional)
print("Test 7: Checking OpenMP library (optional)...")
openmp_paths = [
    "src/openmp/filters.dll",
    "src/openmp/filters.so",
    "src/openmp/filters.dylib"
]

openmp_found = False
for path in openmp_paths:
    if os.path.exists(path):
        print(f"  ✓ OpenMP library found: {path}")
        openmp_found = True
        break

if not openmp_found:
    print(f"  ⚠ OpenMP library not compiled (using Python fallback)")
    print(f"    To compile: cd src/openmp && gcc -fopenmp -O3 -shared -o filters.dll filters.c -lm")

print()
print("="*70)
print("  DIAGNOSTIC COMPLETE")
print("="*70)
print()
print("Next steps:")
print("  1. Terminal 1: python src/server/server.py")
print("  2. Terminal 2: python src/client/client.py")
print()
