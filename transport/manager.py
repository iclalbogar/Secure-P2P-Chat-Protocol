import time
from .packet import TransportPacket

class TransportLayer:
    def __init__(self, carrier, local_addr):
        self.carrier = carrier
        self.addr = local_addr
        self.seq = 0  
        self.exp_seq = 0 
        self.timeout = 2.0  
        
        # List to store ACKs for the sender thread
        self.ack_store = [] 

    def tp_send(self, data: bytes, dest):
        # Create packet with DATA flag
        # DÜZELTME BURADA: seq_num yerine seq kullanıyoruz
        pkt = TransportPacket(
            flags=TransportPacket.FLAG_DATA,
            seq=self.seq,
            payload=data
        )
        raw_pkt = pkt.pack()

        # print(f"[Transport] Sending Seq={self.seq}, Size={len(data)}")

        while True:
            # 1. Send the packet
            self.carrier.send(raw_pkt, dest)

            # 2. Wait for ACK
            # We check the shared list, we do NOT call recv() here directly
            start = time.time()
            
            while (time.time() - start) < self.timeout:
                # Check if the expected ACK is in the list
                found = None
                for ack in self.ack_store[:]:
                    if ack.ack_num == self.seq:
                        found = ack
                        break
                
                if found:
                    # print(f"[Transport] ACK Received: {found.ack_num}")
                    self.ack_store.remove(found)
                    self.seq += 1
                    return True # Success
                
                time.sleep(0.1) # Wait a bit to save CPU

            print("[Transport] Timeout. Resending...")

    def tp_recv(self):
        # Main loop to collect all packets
        while True:
            try:
                # Read from carrier
                raw_data, sender = self.carrier.recv(timeout=0.5)
                
                if not raw_data:
                    continue

                pkt = TransportPacket.unpack(raw_data)
                if not pkt: continue

                # Case A: Received an ACK
                if pkt.flags & TransportPacket.FLAG_ACK:
                    # Store it for tp_send to find
                    self.ack_store.append(pkt)
                    continue 

                # Case B: Received Data
                elif pkt.flags & TransportPacket.FLAG_DATA:
                    # Send ACK back immediately
                    self._send_ack(pkt.seq_num, sender)
                    
                    # Check sequence number
                    if pkt.seq_num == self.exp_seq:
                        self.exp_seq += 1
                        return pkt.payload, sender
                    
                    # Ignore duplicate packets
                    elif pkt.seq_num < self.exp_seq:
                        pass
            
            except Exception as e:
                print(f"[Transport Error] {e}")
                continue

    def _send_ack(self, seq_num, dest):
        # Helper to send an ACK packet
        # DÜZELTME BURADA: ack_num yerine ack kullanıyoruz
        ack = TransportPacket(
            flags=TransportPacket.FLAG_ACK,
            ack=seq_num
        )
        self.carrier.send(ack.pack(), dest)