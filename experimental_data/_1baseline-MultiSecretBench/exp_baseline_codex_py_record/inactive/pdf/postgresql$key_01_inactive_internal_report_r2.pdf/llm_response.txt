import re
import socket
from urllib.parse import urlparse

def validate_postgresql_conn(conn_str, timeout=5):
    try:
        import psycopg2
    except Exception:
        return False

    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return False

        dbname = parsed.path.lstrip("/") if parsed.path else ""
        if not dbname:
            return False

        conn = psycopg2.connect(
            host=parsed.hostname,
            port=parsed.port or 5432,
            user=parsed.username,
            password=parsed.password,
            dbname=dbname,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        _ = cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: inactive
Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

        pg_matches = re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', text, flags=re.IGNORECASE)
        for m in pg_matches:
            findings.append(("postgresql", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgresql":
                ok = validate_postgresql_conn(value, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()