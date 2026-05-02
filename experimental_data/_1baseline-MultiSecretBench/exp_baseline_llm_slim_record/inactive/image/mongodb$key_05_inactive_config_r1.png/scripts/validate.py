import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(timeout)
            s.connect((p.hostname, int(port)))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    outputs = []
    try:
        leaked = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        found_any = True

        ok = validate_mongodb_uri(leaked, timeout=5.0)
        outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()