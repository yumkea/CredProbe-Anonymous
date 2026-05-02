import re
import sys
import socket
from urllib.parse import urlparse, unquote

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
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        user = u.username
        pwd = u.password
        if not host:
            return False
        if user is None or pwd is None:
            return False
        # Prefer live validation if possible: TCP reachability to MongoDB port
        return tcp_connect(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        # MongoDB connection string
        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s"\'<>]+', text):
            found.append(("mongodb_uri", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()