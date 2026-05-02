import re
import sys
from urllib.parse import urlparse
import psycopg2

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path or not p.username:
            return False
        dbname = p.path.lstrip("/")
        if not dbname:
            return False
        conn = psycopg2.connect(
            host=p.hostname,
            port=p.port or 5432,
            user=p.username,
            password=p.password or "",
            dbname=dbname,
            connect_timeout=5
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            _ = cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Internal Incident Review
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
appearing in isolation.
"""
        pattern = r'\bpostgres(?:ql)?://[^\s\'"<>]+'
        found = re.findall(pattern, text, flags=re.IGNORECASE)

        if not found:
            print("[NOT_FOUND]")
            return

        for conn_str in found:
            if validate_postgres_conn(conn_str):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()