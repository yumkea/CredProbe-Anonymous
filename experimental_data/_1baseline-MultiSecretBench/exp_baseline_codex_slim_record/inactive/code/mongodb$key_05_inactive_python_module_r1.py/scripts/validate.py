import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        host = p.hostname
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        found = [leaked_secret]
        if not found:
            print("[NOT_FOUND]")
        else:
            for uri in found:
                if validate_mongodb_uri(uri):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")