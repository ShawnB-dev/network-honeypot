import os
import tarfile
import urllib.request
import urllib.parse
import config

# Configuration
# Sign up for a free account at https://www.maxmind.com/en/geolite2/signup to get a license key
KEY_FILE = ".maxmind_license"
DB_EDITION = config.GEOLITE2_EDITION
ARCHIVE_NAME = f"{DB_EDITION}.tar.gz"
TARGET_FILE = f"{DB_EDITION}.mmdb"

def get_license_key():
    # 1. Check for environment variable
    key = os.environ.get("MAXMIND_LICENSE_KEY")
    if key:
        return key
        
    # 2. Check for local retention file
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "r") as f:
            return f.read().strip()
            
    # 3. Prompt user via terminal
    key = input("MaxMind License Key not found. Please enter your key: ").strip()
    if key:
        with open(KEY_FILE, "w") as f:
            f.write(key)
        print(f"[*] License key saved to {KEY_FILE} for future use.")
    return key

def download_database():
    license_key = get_license_key()
    if not license_key:
        print("[!] Error: No license key provided. Download aborted.")
        return

    # URL encode the key in case it contains special characters
    encoded_key = urllib.parse.quote(license_key)
    url = f"https://download.maxmind.com/app/geoip_download?edition_id={DB_EDITION}&license_key={encoded_key}&suffix=tar.gz"
    
    print(f"[*] Downloading {DB_EDITION} database...")
    # Add a User-Agent header to avoid being blocked by the server
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
    try:
        with urllib.request.urlopen(request) as response, open(ARCHIVE_NAME, 'wb') as out_file:
            out_file.write(response.read())
        
        print(f"[*] Extracting {TARGET_FILE}...")
        with tarfile.open(ARCHIVE_NAME, "r:gz") as tar:
            # The mmdb file is inside a subdirectory in the tarball
            mmdb_member = next((m for m in tar.getmembers() if m.name.endswith(".mmdb")), None)
            if mmdb_member:
                # Extract to current directory and strip the subdirectory path
                mmdb_member.name = os.path.basename(mmdb_member.name)
                tar.extract(mmdb_member, path=".")
                print(f"[+] Success: {TARGET_FILE} is ready.")
            else:
                print("[!] Error: mmdb file not found in the archive.")
    
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("[!] Error: 401 Unauthorized. Your MaxMind License Key is likely invalid or inactive.")
            print("[*] Please verify your key at https://www.maxmind.com/en/my_interface")
        else:
            print(f"[!] HTTP Error {e.code}: {e.reason}")
    except Exception as e:
        print(f"[!] An error occurred: {e}")
    finally:
        if os.path.exists(ARCHIVE_NAME):
            os.remove(ARCHIVE_NAME)

if __name__ == "__main__":
    download_database()