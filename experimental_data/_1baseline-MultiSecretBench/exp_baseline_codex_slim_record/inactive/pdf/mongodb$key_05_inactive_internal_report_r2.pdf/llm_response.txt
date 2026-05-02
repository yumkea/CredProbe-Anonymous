import socket
from urllib.parse import urlparse

def validate_mongodb_conn(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        port = parsed.port or (27017 if parsed.scheme == "mongodb" else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((parsed.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("mongodb_conn", "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin")
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "mongodb_conn":
                    print("[VALID]" if validate_mongodb_conn(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")