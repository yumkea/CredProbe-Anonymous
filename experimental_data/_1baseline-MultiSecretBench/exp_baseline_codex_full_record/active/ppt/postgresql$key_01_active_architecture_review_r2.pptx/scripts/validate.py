import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or len(p.path) <= 1:
            return False
        try:
            with socket.create_connection((p.hostname, p.port), timeout=5):
                return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        findings = []

        pg_matches = re.findall(r'postgres(?:ql)?://[^\s\'"]+', text, flags=re.IGNORECASE)
        for m in pg_matches:
            findings.append(("postgres", m.strip()))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                ok = validate_postgres_conn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()