# Parallel Image Processing System  
### Using MPI, OpenMP, and Socket Programming (Python + C)

---

## Project Overview

The **Parallel Image Processing System** is a distributed and parallel computing project that performs real-time image processing using three major technologies:

- **Socket Programming** for client-server communication
- **MPI (Message Passing Interface)** for distributing image data across multiple processes
- **OpenMP** for multithreaded pixel-level processing inside each process

The system applies common image processing operations such as:

- Grayscale Conversion  
- Gaussian Blur  
- Edge Detection (Sobel Filter)  

The system is designed to process large images efficiently by splitting them across machines and CPU cores.

---

## Problem Statement

Traditional image processing is slow when dealing with large or high-resolution images. Modern applications like satellite imaging, medical imaging, AI vision systems require **high speed and scalable processing**.

This project solves this problem by creating a system that:

- Splits images into chunks
- Distributes processing across nodes (MPI)
- Uses multithreading at CPU level (OpenMP)
- Reconstructs the final processed image

---

## Complete Folder Structure

parallel-image-processing-system/
│
├── context.md
├── README.md
├── requirements.txt
├── run_instructions.md
│
├── venv/ # Python Virtual Environment
│
├── data/ # Image dataset
│ └── cifar-10-batches-py/
│ ├── data_batch_1
│ ├── data_batch_2
│ ├── data_batch_3
│ ├── data_batch_4
│ ├── data_batch_5
│ └── test_batch
│
├── docs/
│ ├── architecture.md
│ ├── performance.md
│ └── diagrams/
│
├── src/
│ ├── client/
│ │ └── client.py # Client application
│ │
│ ├── server/
│ │ └── server.py # Socket server
│ │
│ ├── mpi/
│ │ ├── mpi_manager.py # Master–worker MPI code
│ │ └── worker_node.py # Worker logic
│ │
│ └── openmp/
│ └── filters.c # C file using OpenMP
│
├── tests/
│ └── test_images/
│ ├── sample1.jpg
│ ├── sample2.jpg
│
└── results/
└── output_images/


---

## System Architecture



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



---

## Detailed Project Flow

### Step 1 – Client

- User uploads an image
- Selects filter (Grayscale, Blur, Edge)
- Image sent to server through TCP sockets

### Step 2 – Server

- Receives image
- Starts MPI execution
- Passes task info to MPI Master process

### Step 3 – MPI Master

- Converts image into pixel matrix
- Splits image into chunks
- Scatters chunks to worker nodes

### Step 4 – MPI Workers

- Each worker uses **OpenMP** to parallelize pixel operations
- Applies selected filters

### Step 5 – Aggregation

- Worker nodes send results back to master
- MPI gathers all image chunks
- Master reconstructs full image

### Step 6 – Final Output

- Final image returned to server
- Image sent back to client
- Client displays or saves the image

---

## Dataset Information

We use the **CIFAR-10 Dataset**.

Download link:
https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz

Why this dataset:
- Real-world, widely used image dataset
- Suitable size for MPI and OpenMP testing
- Easy to load in Python

---

## Team Member Responsibilities

| Member | Role | Work Description |
|--------|------|------------------|
| Member 1 | Client Developer | Builds client app, handles image upload & display |
| Member 2 | Server Developer | Builds socket server and request handling |
| Member 3 | MPI Developer | Implements master–worker MPI infrastructure |
| Member 4 | OpenMP Developer | Writes C code with OpenMP for parallel image filters |

---

## Environment Setup


python -m venv venv
source venv/bin/activate # Linux / Mac
venv\Scripts\activate # Windows
pip install mpi4py numpy pillow opencv-python



---

## Features Implemented

- Distributed image processing
- Multi-threaded pixel computation
- Multiple filter support
- High-speed parallel execution

---

## Future Work

- Real-time video processing
- GPU integration
- GUI front-end
- Cloud-based cluster execution

---

## Conclusion

This project demonstrates a real-world implementation of distributed and parallel systems using **MPI, OpenMP, and Socket Programming**. It efficiently processes images with scalable performance and clear separation of responsibilities among team members.


