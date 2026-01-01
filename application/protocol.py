import struct
from .security import SecurityManager

class AppPacket:
    # Message types constants
    TYPE_HELLO = 0x01
    TYPE_DATA  = 0x02
    TYPE_EXIT  = 0x03

    def __init__(self, m_type, body):
        self.m_type = m_type
        self.body = body  # Encrypted or plain bytes

    def to_bytes(self) -> bytes:
        # Convert packet to binary format
        # Format: [TYPE (1 byte)] + [BODY]
        header = struct.pack("!B", self.m_type)
        return header + self.body

    @staticmethod
    def from_bytes(data: bytes):
        # Parse incoming binary data
        if not data or len(data) < 1:
            return None
        
        # First byte is the type
        t = data[0]
        # Rest is the body content
        b = data[1:]
        
        return AppPacket(t, b)


class AppLayer:
    def __init__(self, transport, mode="DEFAULT", key=None):
        # Setup transport and security mode
        self.trans = transport
        self.mode = mode
        
        # Initialize security manager with the shared key
        self.sec_mgr = SecurityManager(key)

    def send_msg(self, message: str, dest):
        # Prepare and send the message
        
        # Check if we need encryption
        final_body = b""
        if "SECURE" in self.mode:
            final_body = self.sec_mgr.encrypt(message)
        else:
            # Just encode text to bytes
            final_body = message.encode('utf-8')

        # Create packet with DATA type
        pkt = AppPacket(AppPacket.TYPE_DATA, final_body)
        raw_bytes = pkt.to_bytes()

        # Send using transport layer
        return self.trans.tp_send(raw_bytes, dest)

    def read_msg(self):
        # Receive data from transport layer
        raw_data, sender = self.trans.tp_recv()
        
        if not raw_data:
            return None, None

        # Try to parse the packet
        pkt = AppPacket.from_bytes(raw_data)
        if not pkt:
            return None, None

        # Handle normal messages
        if pkt.m_type == AppPacket.TYPE_DATA:
            # Decrypt if mode is SECURE
            if "SECURE" in self.mode:
                decrypted = self.sec_mgr.decrypt(pkt.body)
                if decrypted is None:
                    return "[Decryption Failed]", sender
                return decrypted, sender
            else:
                # Normal text decoding
                return pkt.body.decode('utf-8'), sender
        
        # Handle connection requests
        elif pkt.m_type == AppPacket.TYPE_HELLO:
            return "[SYSTEM] Hello Request Received", sender
            
        return None, None