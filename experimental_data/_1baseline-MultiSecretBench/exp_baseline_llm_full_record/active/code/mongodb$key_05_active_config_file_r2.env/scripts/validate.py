import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        findings = []
        text = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET\s*=\s*"(mongodb(?:\+srv)?://[^"\s]+)"', text)
        if m:
            findings.append(("mongodb_uri", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()