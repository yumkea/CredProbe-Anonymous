import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        if not p.path or p.path == "/":
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=p.port,
                user=p.username,
                password=p.password,
                dbname=p.path.lstrip("/"),
                connect_timeout=5
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            try:
                s = socket.create_connection((p.hostname, p.port), timeout=5)
                s.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

def main():
    try:
        text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        found = re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', text, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
            return
        for c in found:
            print("[VALID]" if validate_postgres_conn(c) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()