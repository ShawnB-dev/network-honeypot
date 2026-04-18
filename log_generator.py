import json
import uuid
import random
import datetime
import os
import config

LOG_FILE = "logs/synthetic_activity.json"
USERNAMES = ["root", "admin", "user", "oracle", "test", "support", "pi", "azureuser"]
PASSWORDS = ["123456", "password", "admin123", "root", "qwerty", "p@ssword"]
LOCATIONS = [
    ("USA", "New York", 40.71, -74.00),
    ("China", "Beijing", 39.90, 116.40),
    ("Germany", "Berlin", 52.52, 13.40),
    ("Brazil", "Sao Paulo", -23.55, -46.63),
    ("Russia", "Moscow", 55.75, 37.61)
]

def generate_random_ip():
    return ".".join(map(str, (random.randint(1, 255) for _ in range(4))))

def create_synthetic_session():
    session_id = str(uuid.uuid4())
    ip = generate_random_ip()
    country, city, lat, lon = random.choice(LOCATIONS)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
    
    base_log = {
        "timestamp": timestamp,
        "session_id": session_id,
        "source_ip": ip,
        "source_port": random.randint(30000, 65000),
        "service_port": config.LISTEN_PORT,
        "source_country": country,
        "source_city": city,
        "source_latitude": lat,
        "source_longitude": lon
    }

    events = []
    
    # 1. Connection
    events.append({**base_log, "level": "INFO", "message": f"Connection from {ip} detected.", "event_type": "initial_connection", "event_sequence": 1})
    
    # 2. Username Attempt
    user = random.choice(USERNAMES)
    events.append({**base_log, "level": "INFO", "message": f"Username attempt: {user}", "event_type": "username_attempt", "username_attempted": user, "event_sequence": 2})
    
    # 3. Password Attempt (Sometimes)
    if random.random() > 0.2:
        pwd = random.choice(PASSWORDS)
        events.append({**base_log, "level": "INFO", "message": "Password attempt captured.", "event_type": "password_attempt", "password_attempted": pwd, "event_sequence": 3})
        
        # 4. Close
        events.append({**base_log, "level": "INFO", "message": "Connection closed.", "event_type": "connection_closed", "event_sequence": 4})
    else:
        # Simulate a timeout
        events.append({**base_log, "level": "WARNING", "message": "Connection timed out.", "event_type": "connection_timeout", "event_sequence": 3})

    return events

def run_generator(count=10):
    print(f"[*] Generating {count} synthetic sessions in {LOG_FILE}...")
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        for _ in range(count):
            session_events = create_synthetic_session()
            for event in session_events:
                f.write(json.dumps(event) + "\n")
                
    print(f"[+] Done. Generated {sum(len(create_synthetic_session()) for _ in range(count))} log entries.")

if __name__ == "__main__":
    run_generator(20)