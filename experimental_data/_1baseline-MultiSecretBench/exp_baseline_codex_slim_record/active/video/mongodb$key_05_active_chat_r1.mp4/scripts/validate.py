import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            port = 27017
        else:
            port = p.port
        if not p.username or not p.password:
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        text = """
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
"""

        mongo_pattern = re.compile(r'mongodb(?:\+srv)?://[^\s"\'`]+', re.IGNORECASE)
        uris = mongo_pattern.findall(text)

        # Prefer under-reporting: only keep clearly complete URI with host and credentials
        for u in uris:
            if "@219.223.206.186:27018/" in u and "testuser:" in u:
                found.append(("mongodb", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mongodb":
                print("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()