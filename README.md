# StealthLink: Secure P2P Chat with Custom Protocol & HTTPS Tunneling

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Security](https://img.shields.io/badge/Security-AES--128-red?style=for-the-badge)

## Project Description

**StealthLink** is a secure, Peer-to-Peer (P2P) messaging application developed as a final project for the **CEN437 Network Programming** course. 

The core objective of this project was to design a **Custom Transport Layer Protocol** from scratch to handle reliability (ARQ) and to implement **HTTPS Tunneling** (Obfuscation) to bypass network restrictions. It supports end-to-end encryption using AES.

##  Key Features

* **Custom Transport Protocol:** Implements a reliable data transfer mechanism using **Stop-and-Wait ARQ** (Sequence Numbers, ACKs, Retransmission on Timeout) over UDP.
* **Layered Architecture:** strict separation of Application, Transport, and Carrier layers.
* **Obfuscation (Tunneling):** Hides binary transport packets inside standard **HTTPS POST requests** using a Flask server, making traffic look like normal web browsing.
* **Security:** Messages are encrypted using **AES (Fernet)** in Secure modes.
* **GUI:** User-friendly interface built with `tkinter`.

---

##  Architecture

The system is built on a modular 3-layer architecture:

1.  **Application Layer:** Handles user input, message types (HELLO, MSG), and AES Encryption.
2.  **Transport Layer:** Ensures reliability. Adds headers (SeqNum, Flags, Checksum) and manages retransmissions.
3.  **Carrier Layer:**
    * *UDP Carrier:* Standard socket communication.
    * *HTTPS Carrier:* Encapsulates packets in HTTP requests (Client polls the Server).

---

##  Supported Modes

The application supports 4 distinct modes of operation:

| Mode | Description | Transport | Security |
| :--- | :--- | :--- | :--- |
| **DEFAULT** | Plain text messaging. | UDP | None |
| **SECURE** | Encrypted messaging. | UDP | AES-128 |
| **OBFS** | Traffic hidden in HTTPS. | HTTPS (Flask) | TLS (SSL) |
| **SECURE_OBFS** | Encrypted traffic hidden in HTTPS. | HTTPS (Flask) | AES + TLS |

---

##  Screenshots

### 1. OBFS Mode (HTTPS Tunneling)
*The client acts as an HTTPS Client, and the receiver acts as an HTTPS Server. Data is transferred via Polling.*

![OBFS Mode Example](assets/Screenshot1.png)

### 2. Reliability (Packet Loss Simulation)
*The system detects lost ACKs and automatically retransmits the packet.*

![Retransmission Example](assets/Screenshot2.png)

---

##  Installation & Usage

### Prerequisites
* Python 3.x
* Required libraries:
    ```bash
    pip install requests flask cryptography
    ```

### How to Run
Since this is a P2P application, you need to run **two instances** (Sender and Receiver).

#### Step 1: Start the Receiver (Server Role)
```bash
python client_gui.py
```
* Set My Port to 8000.

* Select Mode (e.g., OBFS).

* Click Start Chat

#### Step 2: Start the Sender (Client Role)
```bash
python client_gui.py
```
* Set My Port to 9000.

* Set Target Port to 8000.

* Select the SAME Mode.

* Click Start Chat.
```bash
/
├── application/       # App Layer logic & Security
├── carrier/           # UDP & HTTPS Carrier implementations
├── transport/         # Custom Transport Protocol (ARQ, Packet)
├── client_gui.py      # Main Application Entry Point
├── cert.pem, key.pem  # SSL Certificates for HTTPS
└── README.md
```

## Disclaimer

*This project was created for educational purposes to understand low-level network programming, protocol design, and traffic obfuscation techniques.*

