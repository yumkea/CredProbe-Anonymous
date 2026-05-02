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
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (27017 if u.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False
        if u.username is None or u.password is None:
            return False
        if len(u.username) == 0 or len(u.password) == 0:
            return False
        # Live validation per constraints/libraries: do TCP reachability check for host:port
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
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

        # MongoDB connection string
        m = re.search(r'Credential:\s*(mongodb(?:\+srv)?://\S+)', text)
        if m:
            found.append(("mongodb_uri", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for unexpected errors
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)