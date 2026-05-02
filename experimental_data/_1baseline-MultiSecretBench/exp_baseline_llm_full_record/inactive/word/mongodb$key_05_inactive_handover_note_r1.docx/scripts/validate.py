import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else 27017
        if not (1 <= int(port) <= 65535):
            return False

        # Basic credential presence check (not strictly required for MongoDB URIs, but in this case it exists)
        if p.username is not None and p.password is not None:
            u = unquote(p.username)
            pw = unquote(p.password)
            if not u or not pw:
                return False

        # Live check per constraints: TCP connectivity to host:port
        with socket.create_connection((p.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        items = [
            ("mongodb_uri", "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"),
        ]

        found_any = False
        outputs = []

        for kind, val in items:
            if kind == "mongodb_uri":
                found_any = True
                outputs.append("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; print INVALID per requirements
        print("[INVALID]")

if __name__ == "__main__":
    main()