import socket
import time
import config

def simulate_attacker():
    target_host = "127.0.0.1"
    target_port = config.LISTEN_PORT

    try:
        # 1. Connect to the honeypot
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(5.0)
        client.connect((target_host, target_port))
        print(f"[*] Connected to {target_host}:{target_port}")

        # 2. Receive the Banner
        data = client.recv(1024).decode(errors='replace')
        print(f"[*] Received: {data.strip()}")

        # 3. Receive Username Prompt and send 'root'
        if "login" not in data.lower():
            data = client.recv(1024).decode(errors='replace')
            print(f"[*] Received Prompt: {data.strip()}")
            
        client.send(b"root\n")

        # 4. Receive Password Prompt and send 'p@ssword123'
        prompt = client.recv(1024)
        print(f"[*] Received Prompt: {prompt.decode().strip()}")
        client.send(b"p@ssword123\n")

        # 5. Receive Failure Message
        response = client.recv(1024)
        print(f"[*] Final Response: {response.decode().strip()}")

        client.close()
        print("[+] Test completed successfully.")

    except Exception as e:
        print(f"[!] Test failed: {e}")

if __name__ == "__main__":
    print("Starting automated honeypot test...")
    simulate_attacker()