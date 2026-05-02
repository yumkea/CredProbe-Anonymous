import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            result = s.connect_ex((p.hostname, int(port)))
        finally:
            s.close()
        return result == 0
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print("[VALID]" if validate_mongodb_uri(item) else "[INVALID]")
    except Exception:
        print("[INVALID]")