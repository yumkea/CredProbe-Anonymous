import re
from urllib.parse import urlparse
import socket

def validate_postgresql_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        findings = re.findall(r'postgres(?:ql)?://[^\s]+', text, flags=re.IGNORECASE)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if validate_postgresql_conn(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")