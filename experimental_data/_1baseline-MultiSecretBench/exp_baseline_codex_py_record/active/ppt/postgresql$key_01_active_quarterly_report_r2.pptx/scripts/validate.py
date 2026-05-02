import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        if not (u.path and len(u.path) > 1):
            return False
        s = socket.create_connection((u.hostname, u.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        findings = re.findall(r'postgres(?:ql)?://[^\s]+', text, flags=re.IGNORECASE)
        if not findings:
            print("[NOT_FOUND]")
            return
        for conn in findings:
            if validate_postgres_conn(conn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()