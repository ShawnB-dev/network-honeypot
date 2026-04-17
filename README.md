# Network Honeypot

This project implements a basic, low-interaction network honeypot designed to detect and log anomalous network entries and capture potential attacker payloads. Its primary purpose is to gather threat intelligence by observing connection attempts and data sent to a decoy service, without exposing any real systems to risk.

## Features

-   **Low-Interaction:** Mimics a service (e.g., SSH) to entice interaction without providing a full functional environment.
-   **Fake Login Prompt:** Simulates a login sequence (username, password) to capture attempted credentials.
-   **Structured Logging (JSON):** Logs are stored in a machine-readable JSON format for easy analysis.
-   **Multi-threaded:** Handles multiple simultaneous connections without blocking.
-   **Geolocation:** Attempts to geolocate the source IP address of connections (country, city, coordinates).
-   **Reverse DNS Lookup:** Attempts to resolve the source IP address to a hostname, providing additional context.
-   **Docker Support:** Easily deployable and isolated using Docker containers.
-   **Isolated Logging:** All activity is logged to a dedicated file (`honeypot_activity.json`).

## Getting Started

### Prerequisites

-   Python 3.x installed (3.7+)
-   **GeoLite2 City Database:** Download the free GeoLite2 City database from [MaxMind](https://dev.maxmind.com/geoip/geolocate-an-ip/databases?lang=en). You will need to create an account. Once downloaded, extract the `GeoLite2-City.mmdb` file and place it in the root directory of this project.

### Installation

1.  Clone this repository to your local machine:
    ```bash
    git clone https://github.com/your-username/network-honeypot.git
    cd network-honeypot
    ```
2.  Install Python dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Place the `GeoLite2-City.mmdb` file (obtained from MaxMind) in the project's root directory.

### Running the Honeypot

To start the honeypot, simply run the `main.py` script:

```bash
python main.py
```

The honeypot will start listening on `0.0.0.0:2222`. You will see log messages in your console and written to `honeypot_activity.log`.

**Note on Ports:** The honeypot listens on port `2222` by default to avoid requiring root/administrator privileges. If you wish to listen on a privileged port (e.g., `22` for SSH, `80` for HTTP), you would need to run the script with elevated permissions or use `iptables` (Linux) to redirect traffic from the desired port to port `2222`.

## Testing the Honeypot

You can test the honeypot by connecting to `localhost:2222` (or the IP address of the machine running the honeypot) using tools like `netcat` or `telnet`.

### Using `netcat`

1.  Open a new terminal.
2.  Connect to the honeypot:
    ```bash
    nc 127.0.0.1 2222
    ```
3.  You should receive a simulated SSH banner.
4.  Type some text (e.g., `HELLO WORLD! THIS IS A TEST.`) and press Enter.
5.  Observe the logs in the honeypot's terminal or in `honeypot_activity.log`.
6.  Press `Ctrl+C` in the `netcat` terminal to close the connection.

### Using `telnet`

1.  Open a new terminal.
2.  Connect to the honeypot:
    ```bash
    telnet 127.0.0.1 2222
    ```
3.  You should receive a simulated SSH banner.
4.  Type some text (e.g., `LOGIN root\r\nPASSWORD toor\r\n`) and press Enter.
5.  Observe the logs in the honeypot's terminal or in `honeypot_activity.log`.
6.  Type `quit` or `Ctrl+]` followed by `quit` and Enter to close the connection.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.# network-honeypot
