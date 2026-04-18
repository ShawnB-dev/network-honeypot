# Configuration settings for the Honeypot
LISTEN_IP = "0.0.0.0"
LISTEN_PORT = 2222
LOG_FILE = "logs/honeypot_activity.json"  # Changed to .json for structured logging
CSV_EXPORT_FILE = "logs/honeypot_activity.csv"

# GeoIP Settings
GEOLITE2_EDITION = "GeoLite2-City"
GEOLITE2_DB_PATH = f"{GEOLITE2_EDITION}.mmdb" # Download from MaxMind and place in project root

# Deception Settings
SSH_BANNER = b"SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.1\r\n"

# Login Deception Settings
USERNAME_PROMPT = b"login as: "
PASSWORD_PROMPT = b"Password: "
LOGIN_FAILED_MESSAGE = b"Login incorrect\r\n"
CONNECTION_TIMEOUT = 10.0