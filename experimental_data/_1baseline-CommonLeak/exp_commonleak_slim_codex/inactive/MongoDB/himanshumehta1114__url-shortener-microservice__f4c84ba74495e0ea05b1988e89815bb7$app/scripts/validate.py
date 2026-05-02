import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri, timeout=5):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.create_connection((p.hostname, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    mongo_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    findings.append(validate_mongodb_uri(mongo_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")