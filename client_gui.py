import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import datetime
import traceback
import time

# Import our custom modules
from carrier.udp_carrier import UDPCarrier
from carrier.https_carrier import HttpsCarrier 
from transport.manager import TransportLayer
from application.protocol import AppLayer 

# Shared key for encryption
MY_KEY = b'BiZJpA_vUo4F9iF4y2p7a8k9L0m1N2o3P4q5R6s7T8u='

class ChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CEN437 - Secure Chat v2")
        self.root.geometry("550x650")

        self.carrier = None
        self.trans = None
        self.app = None
        
        self.is_running = False
        self.dest_addr = None
        
        self.build_ui()

    def build_ui(self):
        # Create the main container
        self.main_frame = ttk.Frame(self.root, padding="20")
        
        # Title
        ttk.Label(self.main_frame, text="Connection Settings", font=("Helvetica", 14, "bold")).pack(pady=10)
        
        # Form area
        form = ttk.Frame(self.main_frame)
        form.pack(pady=10)

        self.inputs = {}
        # Labels and default values
        fields = [("Username", "Student"), ("My Port", "9000"), 
                  ("Target IP", "127.0.0.1"), ("Target Port", "8000")]
        
        for i, (lbl, val) in enumerate(fields):
            ttk.Label(form, text=f"{lbl}:").grid(row=i, column=0, sticky="e", pady=5)
            ent = ttk.Entry(form, width=25)
            ent.insert(0, val)
            ent.grid(row=i, column=1, pady=5)
            self.inputs[lbl] = ent

        # Security Mode Selection
        ttk.Label(form, text="Security Mode:").grid(row=4, column=0, sticky="ne", pady=10)
        self.mode_var = tk.StringVar(value="OBFS")
        
        radio_frame = ttk.Frame(form)
        radio_frame.grid(row=4, column=1, sticky="w", pady=5)
        
        opts = [
            ("Default (Plain)", "DEFAULT"),
            ("Secure (AES)", "SECURE"),
            ("OBFS (HTTPS)", "OBFS"),
            ("Secure OBFS", "SECURE_OBFS")
        ]
        
        for text, val in opts:
            ttk.Radiobutton(radio_frame, text=text, variable=self.mode_var, value=val).pack(anchor="w")

        # Start Button
        ttk.Button(self.main_frame, text="Start Chat", command=self.do_start).pack(pady=20)

        # Chat Area
        self.chat_area = ttk.Frame(self.root, padding="10")
        
        self.status_lbl = ttk.Label(self.chat_area, text="", foreground="blue")
        self.status_lbl.pack(pady=(0, 5))

        self.history = scrolledtext.ScrolledText(self.chat_area, state='disabled', height=20)
        self.history.pack(fill=tk.BOTH, expand=True, pady=5)

        # Input Area
        btm_frame = ttk.Frame(self.chat_area)
        btm_frame.pack(fill=tk.X, pady=10)

        self.txt_input = ttk.Entry(btm_frame)
        self.txt_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.txt_input.bind("<Return>", lambda e: self.send_now())

        ttk.Button(btm_frame, text="Send", command=self.send_now).pack(side=tk.RIGHT)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

    def write_log(self, user, msg):
        # Add message to the scrollable text area
        self.history.config(state='normal')
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.history.insert(tk.END, f"[{now}] {user}: {msg}\n")
        self.history.see(tk.END)
        self.history.config(state='disabled')

    def do_start(self):
        # Initialize network layers
        print("--- [DEBUG] Starting System ---")
        try:
            # Get values from UI
            port = int(self.inputs["My Port"].get())
            t_ip = self.inputs["Target IP"].get()
            t_port = int(self.inputs["Target Port"].get())
            self.dest_addr = (t_ip, t_port)
            self.user = self.inputs["Username"].get()
            mode = self.mode_var.get()

            # 1. Setup Carrier
            if "OBFS" in mode:
                # Simple logic: Port 8000 is server, others are clients
                am_i_server = (port == 8000)
                url = None
                
                if not am_i_server:
                    url = f"https://{t_ip}:{t_port}/obfs"
                    print(f"[System] Starting as HTTPS CLIENT. Target: {url}")
                else:
                    print("[System] Starting as HTTPS SERVER.")

                self.carrier = HttpsCarrier(
                    ip="0.0.0.0", 
                    port=port, 
                    is_server=am_i_server, 
                    target_url=url
                )
            else:
                self.carrier = UDPCarrier("0.0.0.0", port)

            # 2. Setup Transport & App Layers
            self.trans = TransportLayer(self.carrier, ("127.0.0.1", port))
            # Note: Changed 'shared_key' to 'key' based on protocol.py refactor
            self.app = AppLayer(self.trans, mode=mode, key=MY_KEY)

            # 3. Switch UI
            self.main_frame.pack_forget()
            self.chat_area.pack(fill=tk.BOTH, expand=True)
            self.status_lbl.config(text=f"Mode: {mode} | Target: {t_ip}:{t_port}")
            
            # 4. Start Receiver Thread
            self.is_running = True
            threading.Thread(target=self.loop_recv, daemon=True).start()
            
            self.write_log("SYSTEM", f"Chat started in {mode} mode.")

        except Exception as e:
            print(f"--- [Start Error] --- : {e}")
            messagebox.showerror("Error", f"Could not start: {e}")

    def loop_recv(self):
        # Background thread to receive messages
        print("--- [DEBUG] Receiver Thread Started ---")
        while self.is_running:
            try:
                if self.app:
                    # Check for new messages
                    # We use the new 'read_msg' method from protocol.py
                    text, sender = self.app.read_msg()
                    
                    if text:
                        print(f"[DEBUG] Msg received: {text}")
                        self.write_log(f"Received ({sender[1]})", text)
                else:
                    time.sleep(1)

            except Exception as e:
                print(f"--- [Thread Error] : {e} ---")
                traceback.print_exc()
                time.sleep(1)

    def send_now(self):
        # Get text from input
        txt = self.txt_input.get()
        if not txt: return
        
        # Send in a separate thread to avoid freezing UI
        threading.Thread(target=self.task_send, args=(txt,)).start()
        
        self.write_log("Me", txt)
        self.txt_input.delete(0, tk.END)

    def task_send(self, text):
        # Use new 'send_msg' method
        ok = self.app.send_msg(text, self.dest_addr)
        if not ok:
            print("ERROR: Message delivery failed (No ACK).")

if __name__ == "__main__":
    root = tk.Tk()
    client = ChatApp(root)
    root.mainloop()