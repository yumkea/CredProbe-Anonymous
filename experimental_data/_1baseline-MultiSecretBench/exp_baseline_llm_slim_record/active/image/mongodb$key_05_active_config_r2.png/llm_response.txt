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
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    mongo_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    findings.append(("mongodb_uri", mongo_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, value in findings:
        ok = False
        try:
            ok = validate_mongodb_uri(value)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")