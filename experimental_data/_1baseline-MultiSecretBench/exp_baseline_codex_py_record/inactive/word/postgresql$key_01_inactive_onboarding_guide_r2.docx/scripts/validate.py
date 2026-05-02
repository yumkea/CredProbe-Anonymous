import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str, timeout=5):
    try:
        import psycopg2
        p = urlparse(conn_str)
        conn = psycopg2.connect(
            dbname=(p.path or "").lstrip("/"),
            user=p.username,
            password=p.password,
            host=p.hostname,
            port=p.port or 5432,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return "[VALID]"
    except Exception:
        try:
            p = urlparse(conn_str)
            host = p.hostname
            port = p.port or 5432
            s = socket.create_connection((host, port), timeout=timeout)
            s.close()
            return "[INVALID]"
        except Exception:
            return "[INVALID]"

def main():
    try:
        text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: inactive
Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        pattern = r'postgres(?:ql)?://[^\s\'"]+'
        matches = re.findall(pattern, text, flags=re.IGNORECASE)

        if not matches:
            print("[NOT_FOUND]")
            return

        for m in matches:
            print(validate_postgres_conn(m))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()