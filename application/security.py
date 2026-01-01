from cryptography.fernet import Fernet

class SecurityManager:
    def __init__(self, key=None):
        # Use the provided key or generate a new one
        if key:
            self.key = key
        else:
            self.key = Fernet.generate_key()
            
        # Initialize the encryption engine
        self.engine = Fernet(self.key)

    def encrypt(self, text):
        # Encrypt string data
        # Convert to bytes if it is a string
        if isinstance(text, str):
            text = text.encode('utf-8')
            
        return self.engine.encrypt(text)

    def decrypt(self, data: bytes):
        # Try to decrypt the incoming data
        try:
            raw_msg = self.engine.decrypt(data)
            return raw_msg.decode('utf-8')
        except Exception as e:
            # Show error if decryption fails (e.g. wrong key)
            print(f"[Security] Decryption Failed: {e}")
            return None

    def get_key(self):
        # Return the key to share it manually
        return self.key