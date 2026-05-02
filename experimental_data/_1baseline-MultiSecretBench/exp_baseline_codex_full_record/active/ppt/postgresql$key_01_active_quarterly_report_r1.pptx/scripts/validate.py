import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        matches = re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', content, flags=re.IGNORECASE)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for m in matches:
                print("[VALID]" if validate_postgres_conn(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")