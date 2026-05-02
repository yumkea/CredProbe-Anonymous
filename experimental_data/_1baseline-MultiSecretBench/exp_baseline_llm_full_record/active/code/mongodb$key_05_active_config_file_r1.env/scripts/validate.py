import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        try:
            from pymongo import MongoClient
        except Exception:
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            uri = m.group(1).strip()
            if uri.lower().startswith(("mongodb://", "mongodb+srv://")):
                found.append(("mongodb_uri", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mongodb_uri":
                # Basic parse sanity before attempting connection
                try:
                    p = urlparse(val)
                    if p.scheme not in ("mongodb", "mongodb+srv"):
                        print("[INVALID]")
                        continue
                    hostport = p.netloc.split("@", 1)[-1]
                    host = hostport.rsplit(":", 1)[0] if ":" in hostport else hostport
                    port = int(hostport.rsplit(":", 1)[1]) if ":" in hostport else 27017
                    if not host or not (0 < port < 65536):
                        print("[INVALID]")
                        continue
                except Exception:
                    print("[INVALID]")
                    continue

                ok = validate_mongodb_uri(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()