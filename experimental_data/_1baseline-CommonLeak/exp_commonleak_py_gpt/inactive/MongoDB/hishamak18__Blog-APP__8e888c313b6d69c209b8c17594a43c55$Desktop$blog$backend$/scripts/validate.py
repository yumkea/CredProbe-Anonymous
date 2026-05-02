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
        if not u.hostname:
            return False
        port = u.port
        if port is None:
            port = 27017
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    mongo_url = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    findings.append(validate_mongodb_uri(mongo_url))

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