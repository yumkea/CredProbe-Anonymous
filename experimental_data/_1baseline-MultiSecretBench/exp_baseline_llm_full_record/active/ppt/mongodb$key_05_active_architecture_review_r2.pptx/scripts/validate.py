import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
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
        if u.username is None or u.password is None:
            return False
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found = []
    content = r"""Architecture Review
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
    m = re.search(r'\bmongodb(?:\+srv)?://[^\s"\']+', content)
    if m:
        found.append(("mongodb_uri", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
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
        sys.exit(0)
    sys.exit(0)