# System Architecture
## Parallel Image Processing System - Detailed Design

---

## Table of Contents

1. [Overview](#overview)
2. [Component Architecture](#component-architecture)
3. [Communication Flow](#communication-flow)
4. [Data Distribution](#data-distribution)
5. [Parallelization Strategy](#parallelization-strategy)
6. [Technology Stack](#technology-stack)

---

## Overview

The Parallel Image Processing System is designed using a **three-tier architecture** that combines distributed computing (MPI) with multithreading (OpenMP) to achieve maximum performance.

### Design Principles

- **Separation of Concerns**: Each layer has distinct responsibilities
- **Scalability**: Easy to add more worker nodes
- **Fault Tolerance**: Graceful degradation if components fail
- **Performance**: Multiple levels of parallelization

---

## Component Architecture

### Layer 1: Presentation Layer (Client)

**Component**: `src/client/client.py`

**Responsibilities**:
- User interface and interaction
- Image file loading
- Filter selection
- Socket communication with server
- Display/save processed results

**Key Features**:
- Simple CLI menu system
- Binary data transmission
- Robust error handling
- Automatic output directory creation

**Communication Protocol**:
```
Client → Server:
- 8 bytes: Message size
- N bytes: Pickled request object
  {
    'image_data': <binary>,
    'filter': <string>,
    'timestamp': <string>
  }

Server → Client:
- 8 bytes: Response size
- N bytes: Pickled response object
  {
    'status': 'success',
    'processed_image': <binary>,
    'filter': <string>
  }
```

---

### Layer 2: Application Layer (Server)

**Component**: `src/server/server.py`

**Responsibilities**:
- Accept client connections (TCP socket server)
- Handle multiple clients concurrently (threading)
- Coordinate with MPI layer
- Manage temporary files
- Response aggregation

**Architecture Pattern**: Multi-threaded Server

```
Server Main Thread
    │
    ├─> Client Handler Thread 1
    │   └─> MPI Process (subprocess)
    │
    ├─> Client Handler Thread 2
    │   └─> MPI Process (subprocess)
    │
    └─> Client Handler Thread N
        └─> MPI Process (subprocess)
```

**Key Features**:
- Thread pool for concurrent clients
- Subprocess management for MPI
- Timeout handling (60 seconds)
- Automatic cleanup of temporary files

---

### Layer 3: Processing Layer (MPI + OpenMP)

#### MPI Master Process

**Component**: `src/mpi/mpi_manager.py` (Rank 0)

**Responsibilities**:
- Image loading and validation
- Image chunking (horizontal splits)
- Work distribution to workers
- Result aggregation
- Final image reconstruction

**Algorithm**:
```python
1. Load image from disk
2. Calculate chunk_size = height / (num_processes - 1)
3. For each worker:
     Split image into horizontal chunk
     Send chunk + filter type to worker
4. Wait for all workers to complete
5. Gather processed chunks
6. Merge chunks vertically
7. Save final image
```

#### MPI Worker Processes

**Component**: `src/mpi/worker_node.py` (Rank 1 to N)

**Responsibilities**:
- Receive image chunk from master
- Apply selected filter
- Send processed chunk back to master

**Processing Pipeline**:
```
Receive Chunk → Apply Filter → Send Result
                    │
                    └─> Uses OpenMP if available
                        Falls back to Python/OpenCV
```

---

### Layer 4: Acceleration Layer (OpenMP)

**Component**: `src/openmp/filters.c`

**Responsibilities**:
- Pixel-level parallel processing
- Optimized filter implementations
- CPU core utilization

**Parallelization Strategy**:

**Grayscale Filter**:
```c
#pragma omp parallel for schedule(dynamic, 1000)
for (int i = 0; i < total_pixels; i++) {
    // Convert each pixel independently
    // No dependencies between pixels
}
```

**Blur Filter**:
```c
#pragma omp parallel for collapse(2) schedule(dynamic)
for (int y = 1; y < height - 1; y++) {
    for (int x = 1; x < width - 1; x++) {
        // Apply convolution kernel
        // Each pixel depends only on neighbors
    }
}
```

**Edge Detection**:
```c
#pragma omp parallel for collapse(2) schedule(dynamic)
for (int y = 1; y < height - 1; y++) {
    for (int x = 1; x < width - 1; x++) {
        // Apply Sobel operators
        // Independent computation per pixel
    }
}
```

---

## Communication Flow

### Complete Request Flow

```
┌─────────┐
│ Client  │
└────┬────┘
     │ 1. Send image + filter request (TCP)
     ▼
┌─────────────┐
│   Server    │
└──────┬──────┘
       │ 2. Save temp file & spawn MPI
       ▼
┌────────────────────┐
│  MPI Master (R0)   │
└──────┬─────────────┘
       │ 3. Split image into chunks
       │
       ├──> 4a. Send chunk to Worker 1
       │         ┌───────────────┐
       │         │ MPI Worker 1  │
       │         │  + OpenMP     │
       │         └───────┬───────┘
       │                 │ 5a. Process chunk
       │                 ▼
       │         5b. Return processed chunk
       │
       ├──> 4b. Send chunk to Worker 2
       │         ┌───────────────┐
       │         │ MPI Worker 2  │
       │         │  + OpenMP     │
       │         └───────┬───────┘
       │                 │ 5c. Process chunk
       │                 ▼
       │         5d. Return processed chunk
       │
       │ 6. Gather all chunks
       │ 7. Merge into final image
       │ 8. Save to file
       ▼
┌─────────────┐
│   Server    │
└──────┬──────┘
       │ 9. Read result & send to client
       ▼
┌─────────┐
│ Client  │
└─────────┘
    10. Display/save result
```

---

## Data Distribution

### Image Chunking Strategy

**Horizontal Splitting**:
```
Original Image (1000x1000)
┌─────────────────────┐
│                     │ ← Chunk 0 (rows 0-249)   → Worker 1
├─────────────────────┤
│                     │ ← Chunk 1 (rows 250-499) → Worker 2
├─────────────────────┤
│                     │ ← Chunk 2 (rows 500-749) → Worker 3
├─────────────────────┤
│                     │ ← Chunk 3 (rows 750-999) → Worker 4
└─────────────────────┘
```

**Why Horizontal?**
- Maintains pixel locality for filters
- Even distribution of work
- Simple merging (vertical stack)
- Cache-friendly for row-major storage

### Load Balancing

- **Dynamic Chunk Size**: Last chunk handles remainder rows
- **Equal Pixel Count**: Each worker processes similar number of pixels
- **OpenMP Dynamic Scheduling**: Adapts to different pixel complexities

---

## Parallelization Strategy

### Three Levels of Parallelism

**Level 1: Distributed (MPI)**
- Multiple processes across machines
- Coarse-grained parallelism
- Image chunk distribution

**Level 2: Shared Memory (OpenMP)**
- Multiple threads within process
- Fine-grained parallelism
- Pixel-level operations

**Level 3: Vectorization (Compiler)**
- SIMD instructions
- CPU-level optimization
- Automatic with `-O3` flag

### Performance Model

For an image with N pixels, P MPI processes, T OpenMP threads:

**Serial Time**: `T_serial = N × C_filter`

**Parallel Time**: `T_parallel ≈ (N / P) × (1 / T) × C_filter + T_comm`

Where:
- `C_filter` = Cost per pixel for filter
- `T_comm` = Communication overhead

**Speedup**: `S = T_serial / T_parallel`

**Efficiency**: `E = S / (P × T)`

---

## Technology Stack

### Programming Languages

| Language | Usage | Why? |
|----------|-------|------|
| Python | Client, Server, MPI orchestration | Rapid development, rich libraries |
| C | OpenMP filters | Performance, low-level control |

### Libraries & Frameworks

| Component | Technology | Purpose |
|-----------|------------|---------|
| MPI | mpi4py | Process distribution |
| OpenMP | GCC/MSVC | Thread parallelization |
| Image I/O | OpenCV (cv2) | Fast image operations |
| Networking | Python socket | TCP communication |
| Serialization | pickle | Object transmission |
| Math | NumPy | Array operations |

### Communication Protocols

- **Client-Server**: TCP/IP sockets (port 5555)
- **MPI**: Message passing (point-to-point)
- **Thread**: Shared memory

---

## Scalability Considerations

### Horizontal Scaling

**Add More MPI Workers**:
```python
# In server.py
mpiexec -n 8  # Instead of 4
```

**Distributed Cluster**:
```bash
mpiexec -hostfile hosts -n 16 python mpi_manager.py ...
```

### Vertical Scaling

**More OpenMP Threads**:
```bash
export OMP_NUM_THREADS=8
```

### Performance Bottlenecks

1. **Network I/O**: Large images take time to transfer
2. **MPI Communication**: Chunk transfer overhead
3. **Disk I/O**: Reading/writing images
4. **Serialization**: pickle overhead

### Optimization Strategies

1. **Image Compression**: Compress before transmission
2. **Async I/O**: Non-blocking operations
3. **Memory Mapping**: Direct memory access
4. **GPU Acceleration**: CUDA for filters

---

## Error Handling & Fault Tolerance

### Server Level
- Timeout for MPI processes (60s)
- Graceful client disconnection
- Temporary file cleanup

### MPI Level
- Validate image loading
- Check chunk integrity
- Synchronization barriers

### Client Level
- Connection retry logic
- File validation
- User-friendly error messages

---

## Security Considerations

**Current Status**: Educational project, not production-ready

**Potential Improvements**:
- Authentication/authorization
- Encrypted communication (TLS)
- Input validation and sanitization
- Rate limiting
- Resource quotas

---

## Future Architecture Enhancements

1. **Microservices**: Break into independent services
2. **Message Queue**: Replace direct socket communication
3. **Container Orchestration**: Docker + Kubernetes
4. **Cloud Native**: Serverless functions
5. **GPU Cluster**: CUDA/OpenCL acceleration
6. **Real-time Streaming**: Video processing pipeline

---

**Last Updated**: December 2025
