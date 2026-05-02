import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.scheme.startswith("mongodb"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port if p.port else 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((p.hostname, port))
            except Exception:
                return False
            finally:
                s.close()
        # Basic credential presence check (for leaked credential-style URI)
        if "@" in uri:
            netloc = uri.split("://", 1)[1].split("/", 1)[0]
            creds = netloc.split("@", 1)[0]
            if ":" not in creds:
                return False
            user, pwd = creds.split(":", 1)
            if not user or not pwd:
                return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found_labels = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
        if m:
            secret = m.group(1).strip()
            if validate_mongodb_uri(secret):
                found_labels.append("[VALID]")
            else:
                found_labels.append("[INVALID]")

        if not found_labels:
            print("[NOT_FOUND]")
        else:
            for lbl in found_labels:
                print(lbl)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()