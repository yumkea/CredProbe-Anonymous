import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017
        if port <= 0 or port > 65535:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if not tcp_check(p.hostname, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    mongo_url = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if re.search(r'\bmongodb(\+srv)?://', mongo_url):
        ok = validate_mongodb_uri(mongo_url)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")