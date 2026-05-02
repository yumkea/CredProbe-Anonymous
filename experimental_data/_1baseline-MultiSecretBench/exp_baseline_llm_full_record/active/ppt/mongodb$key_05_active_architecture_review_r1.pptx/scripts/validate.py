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
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if port < 1 or port > 65535:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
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
        found = []

        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', text):
            found.append(("mongodb_uri", m.group(0).rstrip(").,;")))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)