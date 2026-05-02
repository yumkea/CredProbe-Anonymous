import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb" and not p.port:
            return False
        if not p.username or not p.password:
            return False
        host = p.hostname
        port = p.port if p.port else 27017
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        except Exception:
            return False
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    if re.search(r"^mongodb(\+srv)?:\/\/", leaked_secret):
        findings.append(validate_mongodb_uri(leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")