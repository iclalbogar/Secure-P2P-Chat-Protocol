import socket

class UDPCarrier:
    def __init__(self, ip, port):
        # Save address info
        self.addr = (ip, port)
        
        # Create a standard UDP socket (IPv4)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # Try to bind the socket to the specific port
        try:
            self.sock.bind(self.addr)
            print(f"[Carrier] UDP Socket ready at {ip}:{port}")
        except Exception as e:
            print(f"[Carrier Error] Bind failed: {e}")
            raise e

    def send(self, data: bytes, dest):
        # Send raw bytes to the target address
        self.sock.sendto(data, dest)

    def recv(self, timeout=None):
        # Wait for incoming packets
        self.sock.settimeout(timeout)
        try:
            # Buffer size 4096 is enough for us
            data, sender = self.sock.recvfrom(4096)
            return data, sender
        except socket.timeout:
            # Return nothing if no data arrives
            return None, None
        except Exception as e:
            print(f"[Carrier Error] Read error: {e}")
            return None, None

    def close(self):
        # Close the socket properly
        self.sock.close()