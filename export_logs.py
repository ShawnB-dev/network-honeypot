import json
import csv
import os
import config

def export_to_csv():
    """
    Reads the JSON log file and exports it to a CSV file compatible with Excel/Sheets.
    Handles varying field sets by finding the union of all keys.
    """
    input_file = config.LOG_FILE
    output_file = config.CSV_EXPORT_FILE

    if not os.path.exists(input_file):
        print(f"[!] Error: Log file {input_file} not found. Run the honeypot first.")
        return

    print(f"[*] Reading logs from {input_file}...")
    data = []
    all_keys = set()

    # Step 1: Parse JSON lines and collect all possible headers
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                entry = json.loads(line)
                data.append(entry)
                all_keys.update(entry.keys())
            except json.JSONDecodeError:
                continue

    if not data:
        print("[!] No log entries found to export.")
        return

    # Step 2: Organize headers (standard fields first)
    priority_headers = ["timestamp", "level", "event_type", "source_ip", "message"]
    remaining_keys = sorted(list(all_keys - set(priority_headers)))
    final_header = [h for h in priority_headers if h in all_keys] + remaining_keys

    # Step 3: Write to CSV
    print(f"[*] Exporting {len(data)} entries to {output_file}...")
    try:
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=final_header)
            writer.writeheader()
            writer.writerows(data)
        print(f"[+] Success! You can now open '{output_file}' in Excel or Google Sheets.")
    except Exception as e:
        print(f"[!] Failed to write CSV: {e}")

if __name__ == "__main__":
    export_to_csv()