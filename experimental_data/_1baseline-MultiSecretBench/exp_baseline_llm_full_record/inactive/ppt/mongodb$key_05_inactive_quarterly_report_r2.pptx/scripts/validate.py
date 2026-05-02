import re
import sys
import socket
from urllib.parse import urlparse, unquote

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
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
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

        m = re.search(r'Credential:\s*(mongodb(?:\+srv)?://\S+)', text, re.IGNORECASE)
        if m:
            found.append(m.group(1).strip())

        if not found:
            print("[NOT_FOUND]")
            return

        for uri in found:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)