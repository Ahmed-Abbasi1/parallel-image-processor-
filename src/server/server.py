"""
Socket Server for Parallel Image Processing System
Receives client requests and coordinates with MPI for distributed processing
"""

import socket
import pickle
import os
import sys
import subprocess
from pathlib import Path
import threading

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))


class ImageProcessingServer:
    def __init__(self, host='0.0.0.0', port=5555):
        """Initialize the server"""
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
    
    def start(self):
        """Start the server and listen for connections - NEVER STOPS"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            self.running = True
            
            print("="*60)
            print("  PARALLEL IMAGE PROCESSING SYSTEM - SERVER")
            print("="*60)
            print(f"✓ Server started on {self.host}:{self.port}")
            print(f"✓ Waiting for client connections...")
            print(f"✓ Server WILL NEVER STOP unless you press Ctrl+C")
            print(f"✓ All errors are handled - server keeps running")
            print("="*60 + "\n")
            
            connection_count = 0
            
            # INFINITE LOOP - ONLY Ctrl+C STOPS THIS
            while True:
                try:
                    # Accept connection - this is a BLOCKING call
                    client_socket, client_address = self.socket.accept()
                    connection_count += 1
                    print(f"\n{'='*60}")
                    print(f"✓ Connection #{connection_count} from {client_address}")
                    print(f"{'='*60}")
                    sys.stdout.flush()
                    
                    # Handle client in a separate thread
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address, connection_count),
                        daemon=True
                    )
                    client_thread.start()
                    
                except KeyboardInterrupt:
                    # User pressed Ctrl+C - this is the ONLY way to stop
                    print("\n\n⚠ Ctrl+C detected - stopping server...")
                    break
                    
                except Exception as e:
                    # ANY other error - log it and KEEP RUNNING
                    print(f"\n✗ Error accepting connection: {e}")
                    print("✓ Server recovering and continuing to run...")
                    sys.stdout.flush()
                    import traceback
                    traceback.print_exc()
                    # Continue loop - don't stop!
        
        except KeyboardInterrupt:
            print("\n\n⚠ Server interrupted by user")
        except Exception as e:
            print(f"\n✗ FATAL server error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.stop()
    
    def handle_client(self, client_socket, client_address, connection_num):
        """Handle individual client connection - COMPLETELY SAFE - NEVER CRASHES"""
        try:
            print(f"[Thread-{connection_num}] Started handling {client_address}")
            sys.stdout.flush()
            self._handle_client_inner(client_socket, client_address, connection_num)
        except Exception as e:
            print(f"\n✗ [Thread-{connection_num}] Exception in client handler: {e}")
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
            
            # Try to close socket gracefully
            try:
                client_socket.close()
            except:
                pass
        
        print(f"[Thread-{connection_num}] Finished handling {client_address}")
        sys.stdout.flush()
    
    def _handle_client_inner(self, client_socket, client_address, connection_num):
        """Inner client handler - supports MULTIPLE requests on same connection"""
        request_count = 0
        
        try:
            # LOOP: Handle multiple requests from same client
            while True:
                try:
                    request_count += 1
                    print(f"\n[Thread-{connection_num}] Request #{request_count} from {client_address}")
                    sys.stdout.flush()
                    
                    # Receive request size
                    size_data = client_socket.recv(8)
                    if not size_data:
                        print(f"✓ [Thread-{connection_num}] Client disconnected gracefully")
                        sys.stdout.flush()
                        break  # Client closed connection
                    
                    request_size = int.from_bytes(size_data, byteorder='big')
                    print(f"⟳ [Thread-{connection_num}] Receiving {request_size} bytes...")
                    sys.stdout.flush()
                    
                    # Receive actual request
                    chunks = []
                    bytes_received = 0
                    
                    while bytes_received < request_size:
                        chunk = client_socket.recv(min(4096, request_size - bytes_received))
                        if not chunk:
                            break
                        chunks.append(chunk)
                        bytes_received += len(chunk)
                    
                    # Deserialize request
                    request_data = b''.join(chunks)
                    request = pickle.loads(request_data)
                    
                    image_data = request['image_data']
                    filter_type = request['filter']
                    
                    print(f"✓ [Thread-{connection_num}] Received: {filter_type} filter, {len(image_data)} bytes")
                    sys.stdout.flush()
                    
                    # Save temporary image
                    temp_dir = "temp"
                    os.makedirs(temp_dir, exist_ok=True)
                    temp_input_path = os.path.join(temp_dir, f"input_{threading.get_ident()}_{request_count}.jpg")
                    temp_output_path = os.path.join(temp_dir, f"output_{threading.get_ident()}_{request_count}.jpg")
                    
                    with open(temp_input_path, 'wb') as f:
                        f.write(image_data)
                    
                    # Process image using MPI
                    print(f"⟳ [Thread-{connection_num}] Starting MPI: {filter_type} filter")
                    sys.stdout.flush()
                    processed_image = self.process_with_mpi(temp_input_path, temp_output_path, filter_type, connection_num)
                    
                    # Always send a response (success or failure)
                    if processed_image:
                        response = {
                            'status': 'success',
                            'processed_image': processed_image,
                            'filter': filter_type
                        }
                        print(f"✓ [Thread-{connection_num}] SUCCESS - Sending {len(processed_image)} bytes")
                    else:
                        response = {
                            'status': 'error',
                            'processed_image': b'',
                            'filter': filter_type,
                            'error': 'MPI processing failed'
                        }
                        print(f"✗ [Thread-{connection_num}] FAILED - Sending error")
                    sys.stdout.flush()
                    
                    # Serialize and send response
                    serialized_response = pickle.dumps(response)
                    response_size = len(serialized_response)
                    
                    # Send size first
                    client_socket.sendall(response_size.to_bytes(8, byteorder='big'))
                    
                    # Send actual data
                    client_socket.sendall(serialized_response)
                    
                    print(f"✓ [Thread-{connection_num}] Response sent - Ready for next request")
                    sys.stdout.flush()
                    
                    # Clean up temp files
                    try:
                        if os.path.exists(temp_input_path):
                            os.remove(temp_input_path)
                        if os.path.exists(temp_output_path):
                            os.remove(temp_output_path)
                    except:
                        pass
                    
                except Exception as req_error:
                    print(f"\n✗ [Thread-{connection_num}] Request error: {req_error}")
                    import traceback
                    traceback.print_exc()
                    sys.stdout.flush()
                    
                    # Try to send error response and continue
                    try:
                        error_response = {
                            'status': 'error',
                            'processed_image': b'',
                            'filter': 'none',
                            'error': str(req_error)
                        }
                        serialized_response = pickle.dumps(error_response)
                        response_size = len(serialized_response)
                        client_socket.sendall(response_size.to_bytes(8, byteorder='big'))
                        client_socket.sendall(serialized_response)
                        print(f"✓ [Thread-{connection_num}] Sent error response - Ready for next request")
                        sys.stdout.flush()
                    except Exception as send_err:
                        print(f"✗ [Thread-{connection_num}] Failed to send error: {send_err}")
                        sys.stdout.flush()
                        break  # Connection broken, exit loop
                        
        finally:
            try:
                client_socket.close()
            except:
                pass
            print(f"✓ [Thread-{connection_num}] Connection closed\n")
            sys.stdout.flush()
    
    def process_with_mpi(self, input_path, output_path, filter_type, connection_num):
        """Start MPI processing - NEVER CRASHES SERVER"""
        try:
            # Construct MPI command
            mpi_script = os.path.join("src", "mpi", "mpi_manager.py")
            
            # Use mpiexec to run MPI manager
            # -n 4 means use 4 processes (1 master + 3 workers)
            cmd = [
                "mpiexec",
                "-n", "4",
                sys.executable,
                mpi_script,
                input_path,
                output_path,
                filter_type
            ]
            
            print(f"  [Thread-{connection_num}] MPI Command: {' '.join(cmd)}")
            sys.stdout.flush()
            
            # Execute MPI command - CAPTURE ALL OUTPUT
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60  # 60 second timeout
            )
            
            print(f"\n  [Thread-{connection_num}] MPI Return Code: {result.returncode}")
            if result.stdout and result.stdout.strip():
                print(f"  [Thread-{connection_num}] MPI Output:\n{result.stdout}")
            if result.stderr and result.stderr.strip():
                print(f"  [Thread-{connection_num}] MPI Errors:\n{result.stderr}")
            sys.stdout.flush()
            
            if result.returncode == 0:
                print(f"  ✓ [Thread-{connection_num}] MPI completed successfully")
                
                # Read processed image
                if os.path.exists(output_path):
                    with open(output_path, 'rb') as f:
                        processed_data = f.read()
                    print(f"  ✓ [Thread-{connection_num}] Output image: {len(processed_data)} bytes")
                    sys.stdout.flush()
                    return processed_data
                else:
                    print(f"  ✗ [Thread-{connection_num}] Output file not found: {output_path}")
                    sys.stdout.flush()
                    return None
            else:
                print(f"  ✗ [Thread-{connection_num}] MPI failed with code: {result.returncode}")
                sys.stdout.flush()
                return None
                
        except subprocess.TimeoutExpired as e:
            print(f"  ✗ [Thread-{connection_num}] MPI TIMEOUT after 60 seconds")
            sys.stdout.flush()
            return None
        except Exception as e:
            print(f"  ✗ [Thread-{connection_num}] MPI Exception: {e}")
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
            return None
    
    def stop(self):
        """Stop the server gracefully"""
        self.running = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        print("\n✓ Server stopped gracefully")


def main():
    """Main server application"""
    server = ImageProcessingServer(host='0.0.0.0', port=5555)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n\n⚠ Server interrupted by user")
        server.stop()


if __name__ == "__main__":
    main()
