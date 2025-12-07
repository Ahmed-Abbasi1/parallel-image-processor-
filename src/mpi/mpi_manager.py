"""
MPI Manager - Master Process
Distributes image chunks to worker processes and aggregates results
"""

from mpi4py import MPI
import numpy as np
import cv2
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from mpi.worker_node import process_chunk


def load_image(image_path):
    """Load image using OpenCV"""
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Failed to load image: {image_path}")
        return img
    except Exception as e:
        print(f"Error loading image: {e}")
        return None


def save_image(image, output_path):
    """Save image using OpenCV"""
    try:
        cv2.imwrite(output_path, image)
        return True
    except Exception as e:
        print(f"Error saving image: {e}")
        return False


def split_image(image, num_chunks):
    """Split image into horizontal chunks for distribution"""
    height, width = image.shape[:2]
    chunk_height = height // num_chunks
    
    chunks = []
    for i in range(num_chunks):
        start_row = i * chunk_height
        
        # Last chunk gets remaining rows
        if i == num_chunks - 1:
            end_row = height
        else:
            end_row = (i + 1) * chunk_height
        
        chunk = image[start_row:end_row, :]
        chunks.append(chunk)
    
    return chunks


def merge_chunks(chunks):
    """Merge processed chunks back into full image"""
    return np.vstack(chunks)


def master_process(comm, size, input_path, output_path, filter_type):
    """Master process (Rank 0) - Distributes work and aggregates results"""
    rank = comm.Get_rank()
    
    print(f"[Master] Starting MPI processing with {size} processes")
    print(f"[Master] Input: {input_path}")
    print(f"[Master] Output: {output_path}")
    print(f"[Master] Filter: {filter_type}")
    
    # Load image
    image = load_image(input_path)
    if image is None:
        print("[Master] Failed to load image")
        # Broadcast failure to workers
        for i in range(1, size):
            comm.send(None, dest=i, tag=0)
        return False
    
    print(f"[Master] Image loaded: {image.shape}")
    
    # Split image into chunks (one per worker)
    num_workers = size - 1  # Exclude master
    chunks = split_image(image, num_workers)
    
    print(f"[Master] Split image into {num_workers} chunks")
    
    # Send chunks to workers
    for i in range(num_workers):
        worker_rank = i + 1
        chunk_data = {
            'chunk': chunks[i],
            'filter': filter_type,
            'chunk_id': i
        }
        comm.send(chunk_data, dest=worker_rank, tag=0)
        print(f"[Master] Sent chunk {i} to Worker {worker_rank} (shape: {chunks[i].shape})")
    
    # Receive processed chunks from workers
    processed_chunks = [None] * num_workers
    
    for i in range(num_workers):
        worker_rank = i + 1
        result = comm.recv(source=worker_rank, tag=1)
        chunk_id = result['chunk_id']
        processed_chunks[chunk_id] = result['processed_chunk']
        print(f"[Master] Received processed chunk {chunk_id} from Worker {worker_rank}")
    
    # Merge chunks
    print(f"[Master] Merging {len(processed_chunks)} chunks...")
    final_image = merge_chunks(processed_chunks)
    
    print(f"[Master] Final image shape: {final_image.shape}")
    
    # Save result
    if save_image(final_image, output_path):
        print(f"[Master] Saved processed image to: {output_path}")
        return True
    else:
        print(f"[Master] Failed to save image")
        return False


def worker_process(comm, size):
    """Worker process - Receives chunk, processes it, and sends back result"""
    rank = comm.Get_rank()
    
    print(f"[Worker {rank}] Ready and waiting for work...")
    
    # Receive chunk from master
    data = comm.recv(source=0, tag=0)
    
    if data is None:
        print(f"[Worker {rank}] Received termination signal")
        return
    
    chunk = data['chunk']
    filter_type = data['filter']
    chunk_id = data['chunk_id']
    
    print(f"[Worker {rank}] Received chunk {chunk_id} (shape: {chunk.shape})")
    print(f"[Worker {rank}] Processing with {filter_type} filter...")
    
    # Process chunk using OpenMP (via worker_node.py)
    processed_chunk = process_chunk(chunk, filter_type)
    
    print(f"[Worker {rank}] Finished processing chunk {chunk_id}")
    
    # Send result back to master
    result = {
        'processed_chunk': processed_chunk,
        'chunk_id': chunk_id
    }
    comm.send(result, dest=0, tag=1)
    
    print(f"[Worker {rank}] Sent processed chunk {chunk_id} back to master")


def main():
    """Main MPI entry point"""
    # Initialize MPI
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()
    
    if size < 2:
        if rank == 0:
            print("Error: Need at least 2 MPI processes (1 master + 1 worker)")
            print("Run with: mpiexec -n 4 python mpi_manager.py <input> <output> <filter>")
        return
    
    # Get command line arguments
    if len(sys.argv) < 4:
        if rank == 0:
            print("Usage: mpiexec -n <num_processes> python mpi_manager.py <input_image> <output_image> <filter_type>")
            print("Filter types: grayscale, blur, edge")
        return
    
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    filter_type = sys.argv[3]
    
    # Master or Worker?
    if rank == 0:
        # Master process
        success = master_process(comm, size, input_path, output_path, filter_type)
        if not success:
            print("[Master] Processing failed")
    else:
        # Worker process
        worker_process(comm, size)
    
    # Synchronize all processes
    comm.Barrier()
    
    if rank == 0:
        print("[Master] All processes completed")


if __name__ == "__main__":
    main()
