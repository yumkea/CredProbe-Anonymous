import re
import socket
from urllib.parse import urlparse

def validate_postgresql_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.port or not p.path or p.path == "/":
            return False
        s = socket.create_connection((p.hostname, int(p.port)), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', content, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
            return

        for c in found:
            if validate_postgresql_conn(c):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()