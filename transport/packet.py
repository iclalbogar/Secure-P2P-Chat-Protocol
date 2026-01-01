import struct

class TransportPacket:
    # Header Structure:
    # ! = Network byte order (Big Endian)
    # B = 1 byte (Version, Flags)
    # I = 4 bytes (Seq Num, Ack Num)
    # H = 2 bytes (Length, Checksum)
    FMT = "!BBIIHH"
    
    # Flags constants
    FLAG_DATA = 0x01
    FLAG_ACK  = 0x02
    FLAG_CTRL = 0x04

    def __init__(self, ver=1, flags=0, seq=0, ack=0, payload=b""):
        self.ver = ver
        self.flags = flags
        self.seq_num = seq
        self.ack_num = ack
        self.payload = payload
        self.length = len(payload)
        self.checksum = 0

    def calc_csum(self, data):
        # Simple 16-bit checksum algorithm
        # Add padding if length is odd
        if len(data) % 2 == 1:
            data += b'\x00'
        
        total = 0
        for i in range(0, len(data), 2):
            val = (data[i] << 8) + (data[i+1])
            total = (total + val) & 0xffff
        return total

    def pack(self):
        # Convert packet to bytes for sending
        
        # 1. Create header without checksum
        # We use a temporary format excluding the last 2 bytes (checksum)
        temp_fmt = "!BBIIH"
        temp_hdr = struct.pack(temp_fmt, self.ver, self.flags, 
                               self.seq_num, self.ack_num, self.length)
        
        # 2. Calculate checksum over header + payload
        self.checksum = self.calc_csum(temp_hdr + self.payload)
        
        # 3. Create the real header with checksum included
        real_hdr = struct.pack(self.FMT, 
                               self.ver, self.flags, self.seq_num, 
                               self.ack_num, self.length, self.checksum)
        
        return real_hdr + self.payload

    @classmethod
    def unpack(cls, data):
        # Convert received bytes back to object
        hdr_size = struct.calcsize(cls.FMT)
        
        if len(data) < hdr_size:
            return None
        
        # Read header
        hdr_bytes = data[:hdr_size]
        v, f, seq, ack, length, csum = struct.unpack(cls.FMT, hdr_bytes)
        
        # Read payload
        body = data[hdr_size : hdr_size + length]
        
        # Create packet object
        pkt = cls(ver=v, flags=f, seq=seq, ack=ack, payload=body)
        pkt.checksum = csum
        
        return pkt