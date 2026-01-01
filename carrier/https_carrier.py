import threading
import time
import requests
import queue
from flask import Flask, request, Response
import logging
import urllib3

# Disable insecure request warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
# Stop flask from printing too many logs
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

class HttpsCarrier:
    def __init__(self, ip, port, is_server=False, target_url=None, cert_file='cert.pem', key_file='key.pem'):
        self.is_server = is_server
        self.ip = ip
        self.port = port
        self.target = target_url 
        
        # Queues for messages
        self.in_box = queue.Queue()
        self.out_box = queue.Queue()
        
        if self.is_server:
            self.run_server(cert_file, key_file)
        else:
            print(f"[Carrier] Polling started... Target: {self.target}")
            # Start client polling in background
            threading.Thread(target=self.poll_loop, daemon=True).start()

    def run_server(self, cert, key):
        self.app = Flask(__name__)
        
        @self.app.route('/obfs', methods=['POST'])
        def handle_post():
            # Get data from client
            raw_data = request.data
            client_ip = request.remote_addr
            
            if raw_data:
                # Add to input queue
                self.in_box.put((raw_data, (client_ip, 9999)))
            
            # Check if we have data to send back
            try:
                reply = self.out_box.get_nowait()
                return Response(reply, status=200, mimetype='application/octet-stream')
            except queue.Empty:
                return Response(b"", status=200)

        # Run flask in a separate thread
        t = threading.Thread(target=lambda: self.app.run(
            host=self.ip, port=self.port, ssl_context=(cert, key), threaded=True
        ), daemon=True)
        t.start()
        
        time.sleep(0.5)
        print(f"[Carrier] HTTPS Server running: https://{self.ip}:{self.port}/obfs")

    def poll_loop(self):
        # Client loop to check for new messages
        while True:
            try:
                # Send empty post to check for data
                resp = requests.post(
                    self.target, 
                    data=b"", 
                    verify=False, 
                    timeout=2.0 
                )
                
                if resp.status_code == 200 and resp.content:
                    # If server sent data back, add to queue
                    # print(f"[Carrier] Downloaded: {len(resp.content)} bytes")
                    self.in_box.put((resp.content, ("server", 80)))

            except Exception as e:
                # Print error if connection fails
                print(f"[Carrier Error] Connection failed: {e}")
                time.sleep(2.0)
            
            time.sleep(0.5)

    def send(self, data: bytes, dest):
        if self.is_server:
            # Server just puts it in outbox
            self.out_box.put(data)
        else:
            # Client sends directly
            try:
                resp = requests.post(
                    self.target, 
                    data=data, 
                    verify=False,
                    timeout=2.0
                )
                if resp.content:
                    self.in_box.put((resp.content, dest))
            except Exception as e:
                print(f"[Carrier Error] Send failed: {e}")

    def recv(self, timeout=None):
        try:
            return self.in_box.get(timeout=timeout)
        except queue.Empty:
            return None, None