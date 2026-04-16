import socket
import threading
import datetime
import logging

# Configuration
LISTEN_IP = "0.0.0.0"
LISTEN_PORT = 2222  # Using a high port to avoid requiring root permissions
LOG_FILE = "honeypot_activity.log"

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

def handle_connection(client_socket: socket.socket, remote_address: tuple):
    """
    Handles the lifecycle of an incoming connection.
    Logs the connection and captures any data sent.
    """
    ip, port = remote_address
    logging.info(f"Anomalous entry detected from {ip}:{port}")
    
    try:
        # Send a generic banner to entice the attacker to send data
        client_socket.sendall(b"SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.1\r\n")
        
        # Set a timeout so we don't hang on idle connections
        client_socket.settimeout(10.0)
        
        data = client_socket.recv(1024)
        if data:
            logging.info(f"Payload captured from {ip}: {data.hex()}")
            logging.info(f"Decoded payload (if ASCII): {data.decode('utf-8', errors='replace').strip()}")
            
    except socket.timeout:
        logging.warning(f"Connection from {ip} timed out.")
    except Exception as e:
        logging.error(f"Error handling connection from {ip}: {e}")
    finally:
        client_socket.close()
        logging.info(f"Connection with {ip} closed.")

def start_honeypot():
    """
    Initializes the server socket and listens for connections.
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((LISTEN_IP, LISTEN_PORT))
        server.listen(5)
        logging.info(f"Honeypot active and listening on {LISTEN_IP}:{LISTEN_PORT}...")
        
        while True:
            client_sock, addr = server.accept()
            # Dispatch each connection to a separate thread
            client_thread = threading.Thread(
                target=handle_connection, 
                args=(client_sock, addr),
                daemon=True
            )
            client_thread.start()
            
    except KeyboardInterrupt:
        logging.info("Shutting down honeypot.")
    except Exception as e:
        logging.critical(f"Honeypot failed to start: {e}")
    finally:
        server.close()

if __name__ == "__main__":
    start_honeypot()
