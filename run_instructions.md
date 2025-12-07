# Run Instructions
## Complete Setup and Execution Guide for Parallel Image Processing System

---

## Table of Contents

1. [Environment Setup](#environment-setup)
2. [Installing Dependencies](#installing-dependencies)
3. [Building OpenMP Library](#building-openmp-library)
4. [Running the System](#running-the-system)
5. [Testing Components](#testing-components)
6. [Troubleshooting](#troubleshooting)

---

## Environment Setup

### Step 1: Activate Virtual Environment

If you haven't created a virtual environment yet:

```powershell
# Create virtual environment
python -m venv venv

# Activate it (Windows PowerShell)
venv\Scripts\Activate.ps1

# Or on Command Prompt
venv\Scripts\activate.bat

# Linux/Mac
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

---

## Installing Dependencies

### Step 2: Install Python Packages

```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt
```

This will install:
- `mpi4py` - MPI bindings for Python
- `numpy` - Numerical computing
- `Pillow` - Image processing
- `opencv-python` - Computer vision library

### Step 3: Install MPI

#### Windows

1. Download Microsoft MPI:
   - Go to: https://www.microsoft.com/en-us/download/details.aspx?id=100593
   - Download both `msmpisetup.exe` and `msmpisdk.msi`
   - Install both files

2. Verify installation:
   ```powershell
   mpiexec -help
   ```

#### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install mpich
```

#### macOS

```bash
brew install mpich
```

---

## Building OpenMP Library

### Step 4: Compile C Filters (Optional but Recommended)

The OpenMP filters provide significant performance improvements.

#### Windows (using MinGW or GCC)

```powershell
# Navigate to openmp directory
cd src\openmp

# Compile
gcc -fopenmp -O3 -shared -o filters.dll filters.c -lm

# Test
gcc -fopenmp -O3 -o test_filters.exe filters.c -lm
./test_filters.exe

# Return to project root
cd ..\..
```

#### Linux

```bash
cd src/openmp

# Build shared library
make so

# Test
make test
make run

cd ../..
```

#### macOS

```bash
cd src/openmp

# Install GCC if needed
brew install gcc

# Build
gcc-13 -fopenmp -O3 -shared -o filters.dylib filters.c -lm

cd ../..
```

**Note**: If compilation fails, the system will still work using Python fallback implementations.

---

## Running the System

### Step 5: Start the Server

Open a terminal and run:

```powershell
python src\server\server.py
```

You should see:
```
=============================================================
  PARALLEL IMAGE PROCESSING SYSTEM - SERVER
=============================================================
✓ Server started on 0.0.0.0:5555
✓ Waiting for client connections...
=============================================================
```

### Step 6: Start the Client

Open a **new terminal** (keep the server running) and run:

```powershell
# Activate venv first
venv\Scripts\Activate.ps1

# Run client
python src\client\client.py
```

You should see:
```
🚀 Starting Image Processing Client...
✓ Connected to server at localhost:5555

==================================================
  PARALLEL IMAGE PROCESSING SYSTEM - CLIENT
==================================================

Available Filters:
  1. Grayscale Conversion
  2. Gaussian Blur
  3. Edge Detection (Sobel)
  4. Exit
==================================================
```

### Step 7: Process an Image

1. Choose a filter (1-3)
2. Enter image path (e.g., `tests\test_images\sample1.jpg`)
3. Wait for processing
4. Find output in `results\output_images\`

**Example Session**:
```
Select filter (1-4): 1

Enter image path: tests\test_images\sample1.jpg

✓ Loaded image: tests\test_images\sample1.jpg (25670 bytes)

⟳ Processing image with grayscale filter...
✓ Sent request: grayscale filter, 25712 bytes
⟳ Receiving response (25680 bytes)...
✓ Received processed image
✓ Saved processed image to: results\output_images\sample1_grayscale.jpg

✓ Image processing complete!
```

---

## Testing Components

### Test 1: Test Filter Functions

```powershell
python src\mpi\worker_node.py
```

Expected output:
```
==================================================
Testing Image Filters
==================================================

Testing grayscale filter...
  Input shape: (100, 100, 3)
  Output shape: (100, 100, 3)
  ✓ grayscale filter works

Testing blur filter...
  Input shape: (100, 100, 3)
  Output shape: (100, 100, 3)
  ✓ blur filter works

Testing edge filter...
  Input shape: (100, 100, 3)
  Output shape: (100, 100, 3)
  ✓ edge filter works

==================================================
All filter tests passed!
==================================================
```

### Test 2: Test MPI Directly

```powershell
# Create a test image first
# You can copy any image to tests\test_images\test.jpg

mpiexec -n 4 python src\mpi\mpi_manager.py tests\test_images\test.jpg results\output_images\test_output.jpg grayscale
```

This runs the MPI manager directly with 4 processes.

### Test 3: Test OpenMP Library

```powershell
cd src\openmp
.\test_filters.exe
cd ..\..
```

---

## Troubleshooting

### Problem: "mpiexec is not recognized"

**Solution**: Add MPI to your PATH:
- Windows: Add `C:\Program Files\Microsoft MPI\Bin` to System PATH
- Restart your terminal

### Problem: "ImportError: No module named mpi4py"

**Solution**: 
```powershell
pip install mpi4py
```

If that fails on Windows, try:
```powershell
pip install mpi4py --no-cache-dir
```

### Problem: "Server connection refused"

**Solution**: 
- Make sure the server is running first
- Check if port 5555 is available
- Try: `netstat -an | findstr 5555`

### Problem: OpenMP library not loading

**Solution**: 
- This is not critical - system will use Python fallback
- Check if `filters.dll` (Windows) or `filters.so` (Linux) exists in `src/openmp/`
- Recompile if needed

### Problem: "Permission denied" when running scripts

**Solution** (Windows PowerShell):
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: MPI processes hang

**Solution**:
- Press Ctrl+C to stop
- Reduce number of processes: Edit `src/server/server.py`, change `"-n", "4"` to `"-n", "2"`

---

## Performance Tips

1. **More MPI Processes**: Edit server.py to use more processes (e.g., `-n 8`)
2. **Compile OpenMP**: Always compile the C library for best performance
3. **Image Size**: Larger images benefit more from parallelization
4. **CPU Cores**: Use `-n` equal to or less than your CPU core count

---

## Running on Multiple Machines

To run MPI across multiple machines:

1. Set up passwordless SSH between machines
2. Create a hostfile:
   ```
   machine1 slots=4
   machine2 slots=4
   ```
3. Run with hostfile:
   ```bash
   mpiexec -hostfile hosts -n 8 python src/mpi/mpi_manager.py input.jpg output.jpg grayscale
   ```

---

## Quick Reference Commands

```powershell
# Activate environment
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Compile OpenMP (optional)
cd src\openmp; gcc -fopenmp -O3 -shared -o filters.dll filters.c -lm; cd ..\..

# Start server
python src\server\server.py

# Start client (new terminal)
python src\client\client.py

# Test components
python src\mpi\worker_node.py

# Direct MPI test
mpiexec -n 4 python src\mpi\mpi_manager.py input.jpg output.jpg grayscale
```

---

## Next Steps

After successful setup:
1. Try all three filters (grayscale, blur, edge)
2. Test with different image sizes
3. Experiment with different numbers of MPI processes
4. Read `docs/architecture.md` for system design details
5. Check `docs/performance.md` for optimization techniques

---

**🎉 You're all set! Happy parallel processing!**
