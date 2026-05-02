import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port or 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((p.hostname, port))
                return True
            except Exception:
                return False
            finally:
                s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("mongodb_conn", "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"),
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for _, value in findings:
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")