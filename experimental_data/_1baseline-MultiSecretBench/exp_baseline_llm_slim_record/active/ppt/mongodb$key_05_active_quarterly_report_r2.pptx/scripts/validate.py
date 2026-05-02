import re
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (27017 if u.scheme == "mongodb" else 27017)
        return tcp_connect(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found = 0

    content = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    mongo_uris = re.findall(r'\bmongodb(?:\+srv)?://[^\s"<>\]]+', content)
    seen = set()
    for uri in mongo_uris:
        if uri in seen:
            continue
        seen.add(uri)
        found += 1
        ok = validate_mongodb_uri(uri)
        print("[VALID]" if ok else "[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")