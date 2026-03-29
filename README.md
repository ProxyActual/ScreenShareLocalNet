# Screen Streaming Tool

A simple Python-based tool to stream the screen from one system to another on the same network.

## Features

- Real-time screen streaming over local network
- Adjustable frame rate (FPS)
- Compressed data transmission for better performance
- Simple client-server architecture
- Cross-platform support (Windows, Linux, macOS)

## Requirements

- Python 3.7 or higher
- Both systems must be on the same network
- Required Python packages (see requirements.txt)

## Installation

1. Install Python dependencies on both systems:

```bash
pip install -r requirements.txt
```

## Usage

### On the Server (Screen Sharing System)

Run the server script on the computer whose screen you want to share:

```bash
python screen_server.py
```

**With custom options:**

```bash
python screen_server.py --host 0.0.0.0 --port 5555 --fps 20
```

**Arguments:**
- `--host`: IP address to bind to (default: 0.0.0.0 - all interfaces)
- `--port`: Port number (default: 5555)
- `--fps`: Frames per second (default: 20, higher = smoother but more bandwidth)

**Finding your server IP:**
- Windows: `ipconfig` (look for IPv4 Address)
- Linux/Mac: `ifconfig` or `ip addr show`

### On the Client (Viewing System)

Run the client script on the computer where you want to view the screen:

```bash
python screen_client.py <SERVER_IP>
```

**Example:**

```bash
python screen_client.py 192.168.1.100
```

**With custom port:**

```bash
python screen_client.py 192.168.1.100 --port 5555
```

**Arguments:**
- `server_ip`: (Required) IP address of the server
- `--port`: Port number (default: 5555, must match server port)

**Controls:**
- Press `q` to quit the stream
- Press `Ctrl+C` to stop

## How It Works

1. **Server** captures the screen using `mss` library
2. Screen data is serialized using `pickle` and compressed with `zlib`
3. Data is sent over TCP socket to the client
4. **Client** receives, decompresses, and displays the stream using OpenCV

## Troubleshooting

### Connection Refused
- Make sure the server is running before starting the client
- Check that the IP address is correct
- Verify both systems are on the same network
- Check firewall settings (port 5555 must be open)

### Firewall Issues (Windows)
If the connection is blocked, allow Python through Windows Firewall:
1. Go to Windows Defender Firewall
2. Allow an app through firewall
3. Add Python to the allowed apps list

### Poor Performance
- Reduce FPS: `--fps 10` or `--fps 15`
- Close unnecessary applications on both systems
- Check network bandwidth

### Screen Not Displaying
- Make sure OpenCV is properly installed
- Try updating graphics drivers
- Check that the display is detected

## Network Security

**Warning:** This tool does NOT include encryption or authentication. Only use on trusted local networks.

For secure remote access, consider:
- Using a VPN
- Adding SSH tunneling
- Implementing SSL/TLS encryption

## Performance Tips

- **Low bandwidth**: Use `--fps 10` for lower bandwidth usage
- **Smooth streaming**: Use `--fps 30` if network allows
- **Multiple monitors**: Currently streams primary monitor only

## License

Free to use and modify.

## Example Complete Workflow

**System A (IP: 192.168.1.100) - Server:**
```bash
pip install -r requirements.txt
python screen_server.py --fps 20
```

**System B - Client:**
```bash
pip install -r requirements.txt
python screen_client.py 192.168.1.100
```

The client window will display System A's screen in real-time!
