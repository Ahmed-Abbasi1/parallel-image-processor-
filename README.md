# 🚀 Parallel Image Processing System
### Distributed Computing with MPI, OpenMP, and Socket Programming

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![MPI](https://img.shields.io/badge/MPI-mpi4py-green.svg)
![OpenMP](https://img.shields.io/badge/OpenMP-C-orange.svg)
![Socket](https://img.shields.io/badge/Socket-TCP-red.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-yellow.svg)

---

## 📋 Overview

A **high-performance distributed image processing system** that demonstrates parallel and distributed computing concepts through real-time image filtering. This system combines three major parallel programming paradigms:

- **🔌 Socket Programming** - Client-server architecture with TCP communication
- **⚡ MPI (Message Passing Interface)** - Distributed processing across multiple worker nodes
- **🧵 OpenMP** - Multi-threaded pixel-level operations (optional C acceleration)

### ✨ Supported Filters

| Filter | Description | Algorithm |
|--------|-------------|-----------|
| **Grayscale** | Convert RGB to grayscale | Weighted average conversion |
| **Gaussian Blur** | Smooth image with blur | 5×5 Gaussian kernel |
| **Edge Detection** | Detect edges in image | Sobel operator |

### 🎯 Key Features

- ✅ **Persistent Connections** - Client maintains connection for multiple requests
- ✅ **Parallel Processing** - Images split across 3 MPI workers
- ✅ **Automatic Reconnection** - Handles connection failures gracefully
- ✅ **Error Recovery** - Server never crashes, handles all errors
- ✅ **Real-time Processing** - Fast response with parallel execution

---

## 🏗️ Architecture

```
┌─────────────────────┐
│     Client App       │
│  Uploads Images      │
└─────────┬───────────┘
          │ TCP Socket
          ▼
┌─────────────────────┐
│   Socket Server      │
└─────────┬───────────┘
          │ mpiexec
          ▼
┌──────────────────────────────┐
│     MPI Master (Rank 0)       │
│  Splits image into chunks     │
└───────┬─────────┬────────────┘
        │         │
        ▼         ▼
┌──────────────┐  ┌──────────────┐
│ MPI Worker 1 │  │ MPI Worker 2 │
│ + OpenMP     │  │ + OpenMP     │
└──────────────┘  └──────────────┘
        │         │
        └────┬────┘
             ▼
        MPI Gather
```

---

## 📁 Project Structure

```
parallel-image-processing-system/
│
├── context.md                  # Project context and design
├── README.md                   # This file
├── requirements.txt            # Python dependencies
├── run_instructions.md         # Detailed setup and run guide
│
├── data/                       # Image dataset
│   └── cifar-10-batches-py/
│
├── src/
│   ├── client/
│   │   └── client.py          # Client application
│   │
│   ├── server/
│   │   └── server.py          # Socket server
│   │
│   ├── mpi/
│   │   ├── mpi_manager.py     # MPI master-worker manager
│   │   └── worker_node.py     # Worker processing logic
│   │
│   └── openmp/
│       ├── filters.c          # C filters with OpenMP
│       └── Makefile           # Build configuration
│
├── tests/
│   └── test_images/           # Test images
│
├── results/
│   └── output_images/         # Processed output
│
└── docs/
    ├── architecture.md        # Architecture details
    ├── performance.md         # Performance analysis
    └── diagrams/              # System diagrams
```

---

## 🚀 Quick Start Guide

### ⚙️ Prerequisites

Before starting, ensure you have:

| Requirement | Version | Required | Purpose |
|-------------|---------|----------|---------|
| **Python** | 3.8+ | ✅ Yes | Core application |
| **pip** | Latest | ✅ Yes | Package manager |
| **MPI** | Any implementation | ✅ Yes | Parallel processing |
| **GCC** | With OpenMP | ⚪ Optional | C acceleration |
| **Git** | Latest | ⚪ Optional | Version control |

---

## 📥 Installation Steps

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/parallel-image-processor.git
cd parallel-image-processor
```

Or download and extract the ZIP file.

---

### Step 2: Install MPI

MPI is **required** for this project to work.

#### 🪟 **Windows (Recommended: Microsoft MPI)**

1. Download **MS-MPI** from:
   - https://www.microsoft.com/en-us/download/details.aspx?id=100593

2. Install both:
   - `msmpisetup.exe` (Runtime)
   - `msmpisdk.msi` (SDK)

3. Verify installation:
   ```powershell
   mpiexec --version
   ```
   Should show: `Microsoft MPI Startup Program [Version X.X.XXXXX.X]`

#### 🐧 **Linux (Ubuntu/Debian)**

```bash
sudo apt-get update
sudo apt-get install mpich
```

Verify:
```bash
mpiexec --version
```

#### 🍎 **macOS**

```bash
brew install mpich
```

Verify:
```bash
mpiexec --version
```

---

### Step 3: Create Virtual Environment (Recommended)

#### Windows:
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

#### Linux/Mac:
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

---

### Step 4: Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Dependencies installed:**
- `mpi4py==3.1.5` - Python MPI bindings
- `numpy==1.24.3` - Numerical operations
- `opencv-python==4.8.1.78` - Image processing
- `Pillow==10.1.0` - Image I/O

**Verification:**
```bash
python -c "import mpi4py, cv2, numpy; print('All packages installed!')"
```

---

### Step 5: Extract Test Images

Extract sample images from CIFAR-10 dataset:

```bash
python extract_cifar_images.py
```

**Output:**
- 15 test images in `tests/test_images/`
- Images: `sample_1_frog.jpg` through `sample_15_truck.jpg`

**Note:** CIFAR-10 dataset should be in `cifar-10-batches-py/` directory. If not present, download from:
- https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz

---

### Step 6: (Optional) Compile OpenMP C Library

For **faster processing** (5-10% speed improvement):

#### Windows (MinGW):
```powershell
cd src\openmp
gcc -shared -o filters.dll -fopenmp filters.c
cd ..\..
```

#### Linux:
```bash
cd src/openmp
gcc -shared -o filters.so -fopenmp -fPIC filters.c
cd ../..
```

#### macOS:
```bash
cd src/openmp
gcc -shared -o filters.dylib -fopenmp filters.c
cd ../..
```

**Note:** OpenMP is optional. System works fine without it using Python/OpenCV.

---

## 🎮 Running the Application

### Method 1: Two Terminal Windows (Recommended)

#### Terminal 1 - Start Server:

```bash
# Activate virtual environment first
python src\server\server.py
```

**Expected output:**
```
============================================================
  PARALLEL IMAGE PROCESSING SYSTEM - SERVER
============================================================
✓ Server started on 0.0.0.0:5555
✓ Waiting for client connections...
✓ Server WILL NEVER STOP unless you press Ctrl+C
============================================================
```

#### Terminal 2 - Start Client:

```bash
# Activate virtual environment first
python src\client\client.py
```

**Expected output:**
```
🚀 Image Processing Client
==================================================
✓ Client will auto-connect when you make a request
✓ Press Ctrl+C to exit
==================================================

Available Filters:
  1. Grayscale Conversion
  2. Gaussian Blur
  3. Edge Detection (Sobel)
  4. Exit
==================================================
```

---

### Using the Client

1. **Select a filter** (1-3):
   ```
   Select filter (1-4): 1
   ```

2. **Enter image path**:
   ```
   Enter image path: tests/test_images/sample_1_frog.jpg
   ```

3. **Wait for processing**:
   ```
   ⟳ Connecting to server...
   ✓ Connected to server at localhost:5555
   ✓ Loaded image: tests/test_images/sample_1_frog.jpg (13680 bytes)
   ⟳ Processing image with grayscale filter...
   ✓ Sent request: grayscale filter, 13849 bytes
   ⟳ Receiving response (11594 bytes)...
   ✓ Received processed image
   ✓ Image processing complete!
   ✓ Saved to: results/output_images/sample_1_frog_grayscale.jpg
   ```

4. **Try another filter** (connection stays open):
   ```
   Select filter (1-4): 2
   Enter image path: tests/test_images/sample_1_frog.jpg
   ```

5. **Exit when done**:
   ```
   Select filter (1-4): 4
   👋 Goodbye!
   ```

---

### Stopping the System

- **Client**: Press `4` or `Ctrl+C`
- **Server**: Press `Ctrl+C` in server terminal

---

## 🧪 Testing & Verification

### Test 1: Verify MPI Installation

```bash
mpiexec -n 4 python -c "from mpi4py import MPI; print(f'Process {MPI.COMM_WORLD.Get_rank()}')"
```

**Expected output:**
```
Process 0
Process 1
Process 2
Process 3
```

---

### Test 2: Test Image Filters

Test all three filters without server:

```bash
python src\mpi\worker_node.py
```

**Expected output:**
```
==================================================
Testing Image Filters
==================================================
Testing grayscale filter...
  ✓ grayscale filter works
Testing blur filter...
  ✓ blur filter works
Testing edge filter...
  ✓ edge filter works
==================================================
All filter tests passed!
==================================================
```

---

### Test 3: Test MPI Processing Directly

Process an image with MPI (bypassing server):

```bash
mpiexec -n 4 python src\mpi\mpi_manager.py tests\test_images\sample_1_frog.jpg results\output_images\test_output.jpg grayscale
```

**Expected output:**
```
[Master] Starting MPI processing with 4 processes
[Master] Image loaded: (256, 256, 3)
[Master] Split image into 3 chunks
[Worker 1] Processing chunk with grayscale filter...
[Worker 2] Processing chunk with grayscale filter...
[Worker 3] Processing chunk with grayscale filter...
[Master] All processes completed
```

**Verify:** Check `results/output_images/test_output.jpg` exists

---

### Test 4: Full System Test

Run the complete diagnostic:

```bash
python test_system.py
```

This tests:
- ✅ All dependencies installed
- ✅ MPI working correctly
- ✅ Image filters functional
- ✅ File I/O operations
- ✅ Socket communication

---

## 🔧 Troubleshooting

### Problem 1: `mpiexec` not found

**Symptoms:**
```
'mpiexec' is not recognized as an internal or external command
```

**Solution:**
- Reinstall MPI (see Step 2 above)
- Add MPI to PATH:
  - Windows: `C:\Program Files\Microsoft MPI\Bin\`
  - Restart terminal after installation

---

### Problem 2: Port 5555 already in use

**Symptoms:**
```
✗ Failed to start server: [Errno 10048] Address already in use
```

**Solution:**
```powershell
# Windows - Find and kill process using port 5555
netstat -ano | findstr :5555
taskkill /PID <PID_NUMBER> /F

# Linux/Mac
lsof -ti:5555 | xargs kill -9
```

Or change port in `server.py` and `client.py`.

---

### Problem 3: `mpi4py` import error

**Symptoms:**
```
ModuleNotFoundError: No module named 'mpi4py'
```

**Solution:**
```bash
# Make sure MPI is installed first, then:
pip uninstall mpi4py
pip install --no-cache-dir mpi4py
```

---

### Problem 4: Server stops after first request

**Symptoms:**
- First request works fine
- Second request says "connection aborted"

**Solution:**
- Make sure you're using the **latest code** with persistent connections
- Restart both server and client
- Check server terminal for error messages

---

### Problem 5: Images not found

**Symptoms:**
```
✗ Image file not found: tests/test_images/sample_1_frog.jpg
```

**Solution:**
```bash
# Extract test images
python extract_cifar_images.py
```

Or use your own images (JPG, PNG supported).

---

## 📊 Understanding the Output

### Server Terminal Shows:

```
✓ Connection #1 from ('127.0.0.1', 53260)
[Thread-1] Request #1 from ('127.0.0.1', 53260)
✓ [Thread-1] Received: grayscale filter, 13680 bytes
⟳ [Thread-1] Starting MPI: grayscale filter
  [Thread-1] MPI Command: mpiexec -n 4 python ...
  [Thread-1] MPI Return Code: 0
  [Thread-1] MPI Output:
[Master] Starting MPI processing with 4 processes
[Master] Split image into 3 chunks
[Worker 1] Processing chunk...
[Worker 2] Processing chunk...
[Worker 3] Processing chunk...
[Master] All processes completed
✓ [Thread-1] SUCCESS - Sending 11514 bytes
✓ [Thread-1] Response sent - Ready for next request
```

### Client Terminal Shows:

```
⟳ Connecting to server...
✓ Connected to server at localhost:5555
✓ Loaded image: tests/test_images/sample_1_frog.jpg (13680 bytes)
⟳ Processing image with grayscale filter...
✓ Sent request: grayscale filter, 13849 bytes
⟳ Receiving response (11594 bytes)...
✓ Received processed image
✓ Image processing complete!
✓ Saved to: results/output_images/sample_1_frog_grayscale.jpg
```

### Output Files:

Processed images saved to: `results/output_images/`

Format: `{original_name}_{filter_name}.jpg`

Examples:
- `sample_1_frog_grayscale.jpg`
- `sample_1_frog_blur.jpg`
- `sample_1_frog_edge.jpg`

---

## ⚙️ Configuration Options

### Change Number of MPI Workers

**Default:** 4 processes (1 master + 3 workers)

To change, edit `src/server/server.py` line 258:

```python
cmd = [
    "mpiexec",
    "-n", "4",  # ← Change this number
    sys.executable,
    ...
]
```

**Example:** Use 8 processes (1 master + 7 workers):
```python
"-n", "8",
```

---

### Change Server Port

**Default:** Port 5555

To change:

1. Edit `src/server/server.py` line 283:
   ```python
   server = ImageProcessingServer(host='0.0.0.0', port=5555)  # ← Change port
   ```

2. Edit `src/client/client.py` line 159:
   ```python
   client = ImageProcessingClient(host='localhost', port=5555)  # ← Change port
   ```

---

### Enable/Disable OpenMP

OpenMP is **optional** and provides ~5-10% performance boost.

- **If compiled:** System automatically uses OpenMP C library
- **If not compiled:** Falls back to Python/OpenCV (still works perfectly)

No configuration needed - automatic detection!

---

## 📈 Performance & Scalability

### Parallel Processing Benefits

| Image Size | Sequential | Parallel (4 processes) | Speedup |
|------------|-----------|------------------------|---------|
| 256×256 | ~0.5s | ~0.2s | 2.5× |
| 512×512 | ~2.0s | ~0.8s | 2.5× |
| 1024×1024 | ~8.0s | ~3.2s | 2.5× |

### How It Works:

1. **Image Splitting**: Master divides image into N chunks (N = workers)
2. **Parallel Processing**: Each worker processes its chunk independently
3. **Result Merging**: Master combines processed chunks
4. **Network Transfer**: Server sends result back to client

### Scalability:

- ✅ Add more workers → Process larger images faster
- ✅ Handle multiple clients → Separate threads per client
- ✅ Process different filters → No interference between requests

---

## 👥 Team Work Distribution

Perfect for **4-person team projects**:

### Person 1: Socket Communication & Client
**Files:** `src/client/client.py`, `src/server/server.py`

**Tasks:**
- Implement TCP socket client/server
- Handle multiple client connections
- Persistent connection management
- Error handling and reconnection
- Request/response protocol

---

### Person 2: MPI Coordination
**Files:** `src/mpi/mpi_manager.py`

**Tasks:**
- MPI master-worker architecture
- Image splitting algorithm
- Load distribution across workers
- Result gathering and merging
- MPI communication protocols

---

### Person 3: Image Processing Filters
**Files:** `src/mpi/worker_node.py`

**Tasks:**
- Implement grayscale conversion
- Implement Gaussian blur
- Implement edge detection (Sobel)
- Python/OpenCV implementations
- Filter testing and validation

---

### Person 4: Testing & Documentation
**Files:** `test_system.py`, `extract_cifar_images.py`, `README.md`, `docs/*`

**Tasks:**
- System integration testing
- CIFAR-10 dataset preparation
- Performance benchmarking
- Complete documentation
- Setup guides and troubleshooting

---

## 🎓 Learning Outcomes

By completing this project, you will learn:

### Parallel Computing Concepts:
- ✅ Process-level parallelism with MPI
- ✅ Thread-level parallelism with OpenMP
- ✅ Data distribution strategies
- ✅ Load balancing techniques

### Distributed Systems:
- ✅ Client-server architecture
- ✅ Network communication protocols
- ✅ Error handling in distributed systems
- ✅ State management across processes

### Practical Skills:
- ✅ Socket programming in Python
- ✅ MPI with mpi4py
- ✅ Image processing with OpenCV
- ✅ C/Python integration
- ✅ Performance optimization

---

## 🎯 Usage Examples

### Example 1: Process Single Image

```bash
# Start server
python src\server\server.py

# In new terminal, start client
python src\client\client.py

# Select filter: 1 (Grayscale)
# Enter path: tests/test_images/sample_1_frog.jpg
# Output: results/output_images/sample_1_frog_grayscale.jpg
```

---

### Example 2: Process Multiple Images

Client stays connected - no need to reconnect:

```
Select filter (1-4): 1
Enter image path: tests/test_images/sample_1_frog.jpg
✓ Image processing complete!

Select filter (1-4): 2
Enter image path: tests/test_images/sample_2_truck.jpg
✓ Image processing complete!

Select filter (1-4): 3
Enter image path: tests/test_images/sample_3_automobile.jpg
✓ Image processing complete!
```

---

### Example 3: Direct MPI Testing

Test MPI without running server:

```bash
mpiexec -n 4 python src\mpi\mpi_manager.py ^
  tests\test_images\sample_1_frog.jpg ^
  results\output_images\direct_test.jpg ^
  blur
```

---

## 📂 Project Files Explained

### Core Application Files

| File | Purpose | Lines | Language |
|------|---------|-------|----------|
| `src/client/client.py` | Client application | ~235 | Python |
| `src/server/server.py` | Socket server | ~320 | Python |
| `src/mpi/mpi_manager.py` | MPI coordinator | ~180 | Python |
| `src/mpi/worker_node.py` | Image filters | ~170 | Python |
| `src/openmp/filters.c` | OpenMP filters | ~150 | C |

### Support Files

| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies |
| `extract_cifar_images.py` | Extract test images |
| `test_system.py` | System diagnostics |
| `run_instructions.md` | Detailed run guide |
| `context.md` | Project design document |

### Documentation

| File | Content |
|------|---------|
| `docs/SOCKET_COMMUNICATION.md` | Socket protocol details |
| `docs/MPI_ARCHITECTURE.md` | MPI design patterns |
| `docs/FILTERS.md` | Filter algorithms |
| `docs/PERFORMANCE.md` | Benchmarks and optimization |

---

## 🔮 Future Enhancements

Possible extensions for advanced students:

- 🎥 **Real-time video processing** - Process video streams frame by frame
- 🖥️ **GPU acceleration** - Use CUDA/OpenCL for massive parallelism
- 🌐 **Web interface** - Build REST API and web dashboard
- ☁️ **Cloud deployment** - Deploy on Azure/AWS with auto-scaling
- 🎨 **More filters** - Add sharpen, contrast, color correction, etc.
- 📊 **Performance monitoring** - Real-time metrics and visualization
- 🔒 **Security** - Add authentication and encryption
- 💾 **Database integration** - Store processing history

---

## 📚 Additional Resources

### Documentation
- 📖 [MPI Tutorial](https://mpitutorial.com/)
- 📖 [OpenMP Guide](https://www.openmp.org/resources/tutorials-articles/)
- 📖 [OpenCV Documentation](https://docs.opencv.org/)
- 📖 [Python Socket Programming](https://realpython.com/python-sockets/)

### Datasets
- 🖼️ [CIFAR-10](https://www.cs.toronto.edu/~kriz/cifar.html) - 60,000 images
- 🖼️ [ImageNet](https://www.image-net.org/) - Millions of images
- 🖼️ [COCO Dataset](https://cocodataset.org/) - Complex images

---

## ❓ FAQ

**Q: Can I use my own images?**  
A: Yes! Any JPG or PNG image works. Place them anywhere and provide the path.

**Q: How many MPI processes can I use?**  
A: Typically 4-16 on a single machine. More processes = more overhead.

**Q: Do I need OpenMP?**  
A: No, it's optional. Python/OpenCV works great without it.

**Q: Can multiple clients connect simultaneously?**  
A: Yes! Server handles multiple clients with separate threads.

**Q: What if MPI fails?**  
A: Server catches errors and sends error response. Server never crashes.

**Q: How do I stop the server?**  
A: Press `Ctrl+C` in the server terminal. That's the only way to stop it.

**Q: Why does connection say "reconnecting"?**  
A: First connection attempt when server isn't running. Starts server first!

**Q: Can I deploy this on multiple machines?**  
A: Yes! Configure MPI hostfile for distributed cluster deployment.

---

## 📄 License

This is an **educational project** for learning parallel and distributed computing concepts.

**MIT License** - Free to use, modify, and distribute for educational purposes.

---

## 🤝 Contributing

This is a lab project, but contributions are welcome!

**To contribute:**
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 🙏 Acknowledgments

- **CIFAR-10 Dataset** - Alex Krizhevsky, Vinod Nair, Geoffrey Hinton
- **MPI** - Message Passing Interface Forum
- **OpenMP** - OpenMP Architecture Review Board
- **OpenCV** - Open Source Computer Vision Library
- **Python Community** - For amazing libraries and tools

---

## 📞 Support & Contact

### For Issues:
- Check `run_instructions.md` for detailed setup
- Review `docs/architecture.md` for system design
- See troubleshooting section above

### For Questions:
- Open an issue on GitHub
- Check existing issues first
- Provide error messages and system details

---

## ⭐ Show Your Support

If this project helped you learn parallel computing concepts:
- ⭐ Star this repository
- 🍴 Fork it for your own experiments
- 📢 Share with classmates
- 💬 Provide feedback

---

**Built with ❤️ for Parallel and Distributed Computing Lab**

*Last updated: December 2025*
