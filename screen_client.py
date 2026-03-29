"""
Screen Streaming Client
Receives and displays the screen stream from the server.
"""

import socket
import pickle
import zlib
import struct
import cv2
import numpy as np


class ScreenClient:
    def __init__(self, server_ip, port=5555):
        """
        Initialize the screen streaming client.
        
        Args:
            server_ip: IP address of the server
            port: Port number to connect to
        """
        self.server_ip = server_ip
        self.port = port
        
    def start(self):
        """Connect to server and start receiving the stream."""
        # Create socket
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        print(f"[*] Connecting to {self.server_ip}:{self.port}...")
        
        try:
            client_socket.connect((self.server_ip, self.port))
            print("[+] Connected to server")
            print("[*] Receiving stream... (Press 'q' to quit)")
            
            self.receive_stream(client_socket)
            
        except ConnectionRefusedError:
            print(f"[!] Could not connect to {self.server_ip}:{self.port}")
            print("[!] Make sure the server is running")
        except KeyboardInterrupt:
            print("\n[!] Stopped by user")
        except Exception as e:
            print(f"[!] Error: {e}")
        finally:
            client_socket.close()
            cv2.destroyAllWindows()
            print("[*] Client closed")
    
    def receive_stream(self, client_socket):
        """
        Receive and display the screen stream.
        
        Args:
            client_socket: Connected socket to the server
        """
        # Create a resizable window
        cv2.namedWindow('Screen Stream', cv2.WINDOW_NORMAL)
        
        frame_count = 0
        
        while True:
            try:
                # Receive size header (4 bytes)
                size_data = self.recv_exact(client_socket, 4)
                if not size_data:
                    print("[!] Connection closed by server")
                    break
                
                size = struct.unpack("!I", size_data)[0]
                
                # Receive the compressed frame data
                compressed_data = self.recv_exact(client_socket, size)
                if not compressed_data:
                    print("[!] Connection closed by server")
                    break
                
                # Decompress and deserialize
                serialized = zlib.decompress(compressed_data)
                frame_data = pickle.loads(serialized)
                
                # Extract frame information
                width = frame_data['width']
                height = frame_data['height']
                img_bytes = frame_data['data']
                
                # Convert to numpy array and reshape
                img_array = np.frombuffer(img_bytes, dtype=np.uint8)
                img = img_array.reshape((height, width, 3))
                
                # Convert RGB to BGR for OpenCV
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
                
                # Display the frame
                cv2.imshow('Screen Stream', img)
                
                # Check for quit key or window close
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("[!] Quit key pressed")
                    break
                
                # Check if window was closed by user
                if cv2.getWindowProperty('Screen Stream', cv2.WND_PROP_VISIBLE) < 1:
                    print("[!] Window closed by user")
                    break
                
                frame_count += 1
                if frame_count % 100 == 0:
                    print(f"[*] Frames received: {frame_count}")
                    
            except Exception as e:
                print(f"[!] Error receiving frame: {e}")
                break
    
    def recv_exact(self, sock, num_bytes):
        """
        Receive exact number of bytes from socket.
        
        Args:
            sock: Socket to receive from
            num_bytes: Number of bytes to receive
            
        Returns:
            Received data or None if connection closed
        """
        data = b''
        while len(data) < num_bytes:
            chunk = sock.recv(num_bytes - len(data))
            if not chunk:
                return None
            data += chunk
        return data


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Screen Streaming Client')
    parser.add_argument('server_ip', help='IP address of the server')
    parser.add_argument('--port', type=int, default=5555, help='Port to connect to (default: 5555)')
    
    args = parser.parse_args()
    
    client = ScreenClient(server_ip=args.server_ip, port=args.port)
    client.start()
