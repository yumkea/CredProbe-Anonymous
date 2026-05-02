import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn):
    # Live validation per instructions: use psycopg2 connect + SELECT 1
    try:
        import psycopg2
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        dbname = (u.path or "").lstrip("/") or "postgres"
        conn_obj = psycopg2.connect(
            host=u.hostname,
            port=u.port or 5432,
            user=u.username,
            password=u.password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn_obj.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn_obj.close()
    except Exception:
        return False

def main():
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

    found_any = False

    # Extract PostgreSQL connection strings
    pg_candidates = re.findall(r'\bpostgres(?:ql)?://[^\s<>"\'\]]+', text)
    for conn in pg_candidates:
        found_any = True
        try:
            u = urlparse(conn)
            host = u.hostname
            port = u.port or 5432
            # If host/port unreachable, treat as INVALID (live validation fails)
            if not host or not tcp_check(host, port, timeout=5):
                print("[INVALID]")
                continue
            if validate_postgres_conn_string(conn):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")