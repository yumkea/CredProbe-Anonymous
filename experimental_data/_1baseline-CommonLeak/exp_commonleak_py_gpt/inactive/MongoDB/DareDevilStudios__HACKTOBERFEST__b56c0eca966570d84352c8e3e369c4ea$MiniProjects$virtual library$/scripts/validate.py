import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        content = "DATABASE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db\n"
        found = []

        for m in re.finditer(r'(?i)\bmongodb(?:\+srv)?://[^\s\'"#]+', content):
            uri = m.group(0)
            if uri.lower().startswith("mongodb://localhost") or uri.lower().startswith("mongodb://127.0.0.1"):
                continue
            found.append(("mongodb_uri", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, uri in found:
            ok = False
            try:
                ok = validate_mongodb_uri(uri)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()