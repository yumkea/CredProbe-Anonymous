import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str, timeout=5):
    try:
        import psycopg2
    except Exception:
        return False
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        conn = psycopg2.connect(
            dbname=(parsed.path or "").lstrip("/"),
            user=parsed.username,
            password=parsed.password,
            host=parsed.hostname,
            port=parsed.port or 5432,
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
    text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
    try:
        found = re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', text, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
            return
        for conn_str in found:
            ok = validate_postgres_conn(conn_str, timeout=5)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()