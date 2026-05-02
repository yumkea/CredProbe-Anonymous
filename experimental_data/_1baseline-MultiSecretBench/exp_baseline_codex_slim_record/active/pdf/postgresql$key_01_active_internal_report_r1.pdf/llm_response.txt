import re
import sys
from urllib.parse import urlparse
import psycopg2

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None or not p.path or len(p.path) <= 1:
            return False
        port = p.port if p.port else 5432
        dbname = p.path.lstrip("/")
        conn = psycopg2.connect(
            host=p.hostname,
            port=port,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """Internal Incident Review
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
        found = re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', content, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
            return
        for s in found:
            if validate_postgres_conn(s):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()