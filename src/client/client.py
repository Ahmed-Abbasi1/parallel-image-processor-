"""
Client Application for Parallel Image Processing System
Handles image upload and communication with the server via TCP sockets
"""

import socket
import pickle
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))


class ImageProcessingClient:
    def __init__(self, host='localhost', port=5555):
        """Initialize the client with server connection details"""
        self.host = host
        self.port = port
        self.socket = None
    
    def connect(self):
        """Establish connection to the server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(3)  # 3 second timeout for connection
            self.socket.connect((self.host, self.port))
            self.socket.settimeout(None)  # Remove timeout after connection
            print(f"✓ Connected to server at {self.host}:{self.port}")
            return True
        except socket.timeout:
            print(f"✗ Connection timeout: Server not responding")
            self.socket = None
            return False
        except Exception as e:
            print(f"✗ Connection failed: {e}")
            self.socket = None
            return False
    
    def load_image(self, image_path):
        """Load image from file path"""
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            print(f"✓ Loaded image: {image_path} ({len(image_data)} bytes)")
            return image_data
        except Exception as e:
            print(f"✗ Failed to load image: {e}")
            return None
    
    def send_request(self, image_data, filter_type):
        """Send image processing request to server"""
        try:
            # Check if socket is still connected
            if self.socket is None:
                print("⟳ Connecting to server...")
                if not self.connect():
                    return False
            
            # Prepare request package
            request = {
                'image_data': image_data,
                'filter': filter_type,
                'timestamp': str(os.times())
            }
            
            # Serialize and send
            serialized_request = pickle.dumps(request)
            request_size = len(serialized_request)
            
            # Send size first (8 bytes)
            self.socket.sendall(request_size.to_bytes(8, byteorder='big'))
            
            # Send actual data
            self.socket.sendall(serialized_request)
            print(f"✓ Sent request: {filter_type} filter, {request_size} bytes")
            
            return True
        except Exception as e:
            print(f"✗ Failed to send request: {e}")
            self.socket = None  # Mark for reconnection
            return False
    
    def receive_response(self):
        """Receive processed image from server"""
        try:
            # Receive size first
            size_data = self.socket.recv(8)
            if not size_data:
                print("✗ No response from server")
                self.socket = None  # Mark for reconnection
                return None
            
            response_size = int.from_bytes(size_data, byteorder='big')
            print(f"⟳ Receiving response ({response_size} bytes)...")
            
            # Receive actual data
            chunks = []
            bytes_received = 0
            
            while bytes_received < response_size:
                chunk = self.socket.recv(min(4096, response_size - bytes_received))
                if not chunk:
                    break
                chunks.append(chunk)
                bytes_received += len(chunk)
            
            # Deserialize response
            response_data = b''.join(chunks)
            response = pickle.loads(response_data)
            
            # Check response status
            if response.get('status') == 'error':
                print(f"✗ Server error: {response.get('error', 'Unknown error')}")
                return None
            
            print(f"✓ Received processed image")
            return response['processed_image']
            
        except Exception as e:
            print(f"✗ Failed to receive response: {e}")
            self.socket = None  # Mark for reconnection
            return None
    
    def save_image(self, image_data, output_path):
        """Save processed image to file"""
        try:
            with open(output_path, 'wb') as f:
                f.write(image_data)
            print(f"✓ Saved processed image to: {output_path}")
            return True
        except Exception as e:
            print(f"✗ Failed to save image: {e}")
            return False
    
    def disconnect(self):
        """Close connection to server"""
        if self.socket:
            self.socket.close()
            print("✓ Disconnected from server")


def display_menu():
    """Display filter selection menu"""
    print("\n" + "="*50)
    print("  PARALLEL IMAGE PROCESSING SYSTEM - CLIENT")
    print("="*50)
    print("\nAvailable Filters:")
    print("  1. Grayscale Conversion")
    print("  2. Gaussian Blur")
    print("  3. Edge Detection (Sobel)")
    print("  4. Exit")
    print("="*50)


def main():
    """Main client application"""
    print("\n🚀 Image Processing Client")
    print("="*50)
    print("✓ Client will auto-connect when you make a request")
    print("✓ Press Ctrl+C to exit")
    print("="*50)
    
    # Initialize client (no connection yet)
    client = ImageProcessingClient(host='localhost', port=5555)
    
    try:
        while True:
            display_menu()
            
            # Get user choice
            choice = input("\nSelect filter (1-4): ").strip()
            
            if choice == '4':
                print("\n👋 Goodbye!")
                break
            
            # Map choice to filter name
            filter_map = {
                '1': 'grayscale',
                '2': 'blur',
                '3': 'edge'
            }
            
            if choice not in filter_map:
                print("✗ Invalid choice. Please try again.")
                continue
            
            filter_type = filter_map[choice]
            
            # Get image path
            image_path = input("\nEnter image path: ").strip()
            
            if not os.path.exists(image_path):
                print(f"✗ Image file not found: {image_path}")
                continue
            
            # Load image
            image_data = client.load_image(image_path)
            if not image_data:
                continue
            
            # Send request (auto-connects if needed)
            print(f"\n⟳ Processing image with {filter_type} filter...")
            if not client.send_request(image_data, filter_type):
                print("✗ Request failed. Check if server is running.")
                client.socket = None  # Reset connection only on send failure
                continue
            
            # Receive response
            processed_image = client.receive_response()
            if not processed_image:
                print("⚠ No processed image received")
                client.socket = None  # Reset connection only on receive failure
                continue
            
            # Save processed image
            output_dir = "results/output_images"
            os.makedirs(output_dir, exist_ok=True)
            
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}_{filter_type}.jpg")
            
            client.save_image(processed_image, output_path)
            print(f"\n✓ Image processing complete!")
            
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
