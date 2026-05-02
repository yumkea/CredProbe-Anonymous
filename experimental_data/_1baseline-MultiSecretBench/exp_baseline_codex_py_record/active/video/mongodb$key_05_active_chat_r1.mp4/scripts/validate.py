import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        if p.username is None or p.password is None:
            return False
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = [
            "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        ]
        if not findings:
            print("[NOT_FOUND]")
            return
        for item in findings:
            ok = validate_mongodb_uri(item)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()