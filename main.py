import socket
import threading
import uuid
import config
import geoip2.database
from geoip2.errors import AddressNotFoundError
from logger import setup_logger

logger = setup_logger()
geoip_reader = None # Will be initialized in start_honeypot

def _log_session_event(level, message, session_info, event_type, **kwargs):
    """
    Helper to log events with an incrementing sequence number for the session.
    """
    session_info["extra_info"]["event_sequence"] = session_info["extra_info"].get("event_sequence", 0) + 1
    session_info["extra_info"]["event_type"] = event_type
    if kwargs:
        session_info["extra_info"].update(kwargs)
    
    log_func = getattr(logger, level.lower(), logger.info)
    log_func(message, extra=session_info)

def _enrich_session_info(ip: str, port: int, session_id: str) -> dict:
    """
    Enriches the base session information with GeoIP and Reverse DNS data.
    """
    session_extra_info = {
        "extra_info": {
            "session_id": session_id,
            "source_ip": ip,
            "source_port": port,
            "service_port": config.LISTEN_PORT,
            "event_type": "initial_connection",
            "event_sequence": 0
        }
    }

    # --- GeoIP Lookup ---
    if geoip_reader:
        try:
            # Temporarily using 8.8.8.8 to test GeoIP logic
            lookup_ip = "8.8.8.8" if ip == "127.0.0.1" else ip
            response = geoip_reader.city(lookup_ip)
            session_extra_info["extra_info"].update({
                "source_country": response.country.name,
                "source_city": response.city.name,
                "source_latitude": response.location.latitude,
                "source_longitude": response.location.longitude
            })
        except AddressNotFoundError:
            session_extra_info["extra_info"]["source_geo_error"] = "Address not found in GeoIP database."
        except Exception as e:
            session_extra_info["extra_info"]["source_geo_error"] = f"GeoIP lookup failed: {e}"

    # --- Reverse DNS Lookup ---
    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        session_extra_info["extra_info"]["source_hostname"] = hostname
    except socket.herror:
        session_extra_info["extra_info"]["source_hostname_error"] = "No hostname found for IP."
    except socket.timeout:
        session_extra_info["extra_info"]["source_hostname_error"] = "Reverse DNS lookup timed out."
    except Exception as e:
        session_extra_info["extra_info"]["source_hostname_error"] = f"Reverse DNS lookup failed: {e}"
        
    return session_extra_info

def _handle_login_deception(client_socket: socket.socket, session_extra_info: dict):
    """
    Manages the fake login prompt sequence and captures credentials.
    """
    client_socket.sendall(config.USERNAME_PROMPT)
    username_raw = client_socket.recv(1024)
    if not username_raw:
        return
    username = username_raw.decode('utf-8', errors='replace').strip()
    _log_session_event("info", f"Username attempt captured: '{username}'", 
                       session_extra_info, "username_attempt", 
                       username_attempted=username, username_raw_hex=username_raw.hex())

    client_socket.sendall(config.PASSWORD_PROMPT)
    password_raw = client_socket.recv(1024)
    if not password_raw:
        return
    password = password_raw.decode('utf-8', errors='replace').strip()
    _log_session_event("info", f"Password attempt captured: '{password}'", 
                       session_extra_info, "password_attempt", 
                       password_attempted=password, username_raw_hex=password_raw.hex())

    client_socket.sendall(config.LOGIN_FAILED_MESSAGE)

def handle_connection(client_socket: socket.socket, remote_address: tuple):
    """
    Handles the lifecycle of an incoming connection, mimicking a login prompt
    and capturing credentials.
    """
    ip, port = remote_address
    session_id = str(uuid.uuid4())

    session_extra_info = _enrich_session_info(ip, port, session_id)
    logger.info(f"Connection from {ip}:{port} detected.", extra=session_extra_info)
    
    try:
        client_socket.sendall(config.SSH_BANNER)
        client_socket.settimeout(config.CONNECTION_TIMEOUT)
        
        # Delegate login interaction
        _handle_login_deception(client_socket, session_extra_info)
            
    except socket.timeout:
        timeout_extra = {
            "extra_info": session_extra_info["extra_info"].copy()
        }
        timeout_extra["extra_info"].update({
            "event_type": "connection_timeout",
            "message": "Connection timed out after inactivity."
        })
        logger.warning(f"Connection from {ip}:{port} timed out.", extra=timeout_extra)
    except Exception as e:
        error_extra = {
            "extra_info": session_extra_info["extra_info"].copy()
        }
        error_extra["extra_info"].update({
            "event_type": "error_during_interaction",
            "error_message": str(e)
        })
        logger.error(f"Error handling connection from {ip}:{port}: {e}", extra=error_extra)
    finally:
        session_extra_info["extra_info"]["event_type"] = "connection_closed"
        logger.info(f"Connection from {ip}:{port} closed.", extra=session_extra_info)
        try:
            # Signal a graceful shutdown before closing
            client_socket.shutdown(socket.SHUT_RDWR)
        except Exception:
            pass
        client_socket.close()

def start_honeypot():
    """
    Initializes the server socket and listens for connections using config settings.
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    global geoip_reader
    try:
        geoip_reader = geoip2.database.Reader(config.GEOLITE2_DB_PATH)
        logger.info(f"GeoIP {config.GEOLITE2_EDITION} database loaded from {config.GEOLITE2_DB_PATH}")
    except Exception as e:
        logger.warning(f"Could not load GeoIP database: {e}. Geolocation will not be available.")
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((config.LISTEN_IP, config.LISTEN_PORT))
        server.listen(5)
        logger.info(f"Honeypot active and listening on {config.LISTEN_IP}:{config.LISTEN_PORT}...")
        
        while True:
            client_sock, addr = server.accept()
            # Dispatch each connection to a separate thread
            client_thread = threading.Thread(
                target=handle_connection, 
                args=(client_sock, addr),
                daemon=True
            )
            client_thread.start()
            
    except KeyboardInterrupt: # Standard way to stop the honeypot
        logger.info("Honeypot shutting down.")
    except Exception as e:
        logger.critical(f"Honeypot failed to start: {e}")
    finally:
        if geoip_reader:
            geoip_reader.close()
        server.close()

if __name__ == "__main__":
    start_honeypot()
