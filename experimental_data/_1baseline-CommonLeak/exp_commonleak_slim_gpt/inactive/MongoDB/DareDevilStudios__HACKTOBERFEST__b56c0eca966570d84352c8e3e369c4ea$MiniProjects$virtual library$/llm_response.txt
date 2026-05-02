import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    content = """DATABASE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
# DATABASE=mongodb://localhost/librain_db
"""

    m = re.search(r'(?im)^\s*DATABASE\s*=\s*(mongodb(?:\+srv)?://[^\s#]+)\s*$', content)
    if m:
        uri = m.group(1).strip()
        found.append(("mongodb_uri", uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")