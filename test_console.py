# test_console.py

import threading
import time
from carrier.udp_carrier import UDPCarrier
from transport.manager import TransportLayer

# --- ALICI (SERVER) SİMÜLASYONU ---
def start_receiver():
    # 1. Carrier oluştur (Port 8000)
    carrier = UDPCarrier("127.0.0.1", 8000)
    # 2. Transport katmanını bağla
    transport = TransportLayer(carrier, ("127.0.0.1", 8000))
    
    print("\n--- [Receiver] Dinlemeye Başladı ---")
    
    # 3. Mesaj bekle
    # Not: tp_recv fonksiyonu veri gelene kadar bekler (veya hata döner)
    data, sender = transport.tp_recv()
    
    if data:
        print(f"\n✅ [Receiver] MESAJ ALINDI: {data.decode('utf-8')}")
        print(f"   [Receiver] Kimden: {sender}")
    else:
        print("\n❌ [Receiver] Veri alınamadı.")
        
    carrier.close()

# --- GÖNDERİCİ (CLIENT) SİMÜLASYONU ---
def start_sender():
    # Alıcının başlaması için azıcık bekle
    time.sleep(1)
    
    # 1. Carrier oluştur (Port 9000 - farklı port olmalı)
    carrier = UDPCarrier("127.0.0.1", 9000)
    # 2. Transport katmanını bağla
    transport = TransportLayer(carrier, ("127.0.0.1", 9000))
    
    msg = "Merhaba Network Dunyasi!"
    dest = ("127.0.0.1", 8000) # Alıcının adresi
    
    print(f"\n--- [Sender] Gönderiyor: '{msg}' ---")
    
    # 3. Gönder (tp_send, ACK gelene kadar dener)
    success = transport.tp_send(msg.encode('utf-8'), dest)
    
    if success:
        print("\n✅ [Sender] Mesaj başarıyla iletildi ve ACK alındı!")
    else:
        print("\n❌ [Sender] Mesaj iletilemedi (Timeout).")
        
    carrier.close()

if __name__ == "__main__":
    # İki işlemi aynı anda çalıştırmak için Thread kullanıyoruz
    t_recv = threading.Thread(target=start_receiver)
    t_send = threading.Thread(target=start_sender)
    
    t_recv.start()
    t_send.start()
    
    t_recv.join()
    t_send.join()
    print("\n--- Test Bitti ---")