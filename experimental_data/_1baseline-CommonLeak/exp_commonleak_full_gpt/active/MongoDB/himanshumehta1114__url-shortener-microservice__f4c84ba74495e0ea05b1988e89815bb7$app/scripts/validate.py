import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.settimeout(timeout)
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        return tcp_connect(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    outputs = []
    try:
        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        ok = validate_mongodb_uri(mongodb_uri)
        outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    main()