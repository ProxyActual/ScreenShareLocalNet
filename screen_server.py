"""
Screen Streaming Server
Captures the screen and streams it to connected clients over the network.
"""

import socket
import pickle
import zlib
import struct
from mss import mss
import time

class ScreenServer:
    def __init__(self, host='0.0.0.0', port=5555, fps=20):
        """
        Initialize the screen streaming server.
        
        Args:
            host: IP address to bind to (0.0.0.0 means all interfaces)
            port: Port number to listen on
            fps: Frames per second to stream
        """
        self.host = host
        self.port = port
        self.fps = fps
        self.frame_delay = 1.0 / fps
        
    def start(self):
        """Start the screen streaming server."""
        # Create socket
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        # Bind and listen
        server_socket.bind((self.host, self.port))
        server_socket.listen(5)
        
        print(f"[*] Server listening on {self.host}:{self.port}")
        print(f"[*] Streaming at {self.fps} FPS")
        
        try:
            while True:
                print("[*] Waiting for client connection...")
                
                # Accept client connection
                client_socket, address = server_socket.accept()
                print(f"[+] Client connected from {address}")
                
                try:
                    self.stream_screen(client_socket)
                except Exception as e:
                    print(f"[!] Error during streaming: {e}")
                finally:
                    client_socket.close()
                    print("[*] Client connection closed")
                    
        except KeyboardInterrupt:
            print("\n[!] Server stopped by user")
        finally:
            server_socket.close()
            print("[*] Server closed")
    
    def stream_screen(self, client_socket):
        """
        Capture and stream screen to the client.
        
        Args:
            client_socket: Connected client socket
        """
        with mss() as sct:
            # Get the primary monitor
            monitor = sct.monitors[1]
            
            frame_count = 0
            start_time = time.time()
            
            while True:
                loop_start = time.time()
                
                # Capture screen
                screenshot = sct.grab(monitor)
                
                # Convert to bytes
                img_bytes = screenshot.rgb
                width = screenshot.width
                height = screenshot.height
                
                # Create frame data
                frame_data = {
                    'width': width,
                    'height': height,
                    'data': img_bytes
                }
                
                # Serialize and compress
                serialized = pickle.dumps(frame_data)
                compressed = zlib.compress(serialized, level=1)
                
                # Send size header (4 bytes) followed by data
                size = len(compressed)
                try:
                    client_socket.sendall(struct.pack("!I", size) + compressed)
                except (BrokenPipeError, ConnectionResetError):
                    print("[!] Client disconnected")
                    break
                
                # Stats
                frame_count += 1
                if frame_count % 100 == 0:
                    elapsed = time.time() - start_time
                    actual_fps = frame_count / elapsed
                    print(f"[*] Frames sent: {frame_count}, Actual FPS: {actual_fps:.2f}, Size: {size/1024:.1f} KB")
                
                # Maintain frame rate
                elapsed = time.time() - loop_start
                sleep_time = self.frame_delay - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Screen Streaming Server')
    parser.add_argument('--host', default='0.0.0.0', help='IP address to bind to (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5555, help='Port to listen on (default: 5555)')
    parser.add_argument('--fps', type=int, default=20, help='Frames per second (default: 20)')
    
    args = parser.parse_args()
    
    server = ScreenServer(host=args.host, port=args.port, fps=args.fps)
    server.start()
