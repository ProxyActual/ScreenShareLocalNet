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
from PIL import ImageGrab, ImageDraw
import numpy as np
import win32gui
import win32ui
import win32con
import win32api
import ctypes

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
        frame_count = 0
        start_time = time.time()
        
        # Set process DPI aware for accurate cursor positioning
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
        except Exception:
            pass
        
        while True:
            loop_start = time.time()
            
            # Capture screen
            screenshot = ImageGrab.grab(all_screens=False)
            
            # Get cursor position and draw it
            try:
                cursor_pos = win32gui.GetCursorPos()
                
                # Draw cursor on screenshot (cursor_pos is already in the same coordinate space as screenshot)
                draw = ImageDraw.Draw(screenshot)
                cursor_size = 16  # Standard cursor size
                draw.ellipse(
                    [cursor_pos[0] - cursor_size//2, cursor_pos[1] - cursor_size//2,
                     cursor_pos[0] + cursor_size//2, cursor_pos[1] + cursor_size//2],
                    fill=(255, 255, 255), outline=(0, 0, 0), width=2
                )
            except Exception:
                pass  # If cursor capture fails, just send without cursor
            
            # Convert PIL image to RGB bytes
            img_array = np.array(screenshot)
            width = screenshot.width
            height = screenshot.height
            img_bytes = img_array.tobytes()
            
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
