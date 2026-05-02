import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.port or not parsed.username or parsed.password is None:
            return False
        try:
            with socket.create_connection((parsed.hostname, parsed.port), timeout=5):
                return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    results = []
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
        conn_matches = re.findall(r'postgres(?:ql)?://[^\s]+', content, flags=re.IGNORECASE)
        for conn in conn_matches:
            ok = validate_postgres_conn(conn)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()