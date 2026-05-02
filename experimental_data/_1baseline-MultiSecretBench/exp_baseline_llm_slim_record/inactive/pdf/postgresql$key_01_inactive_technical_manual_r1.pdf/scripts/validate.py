import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        # Live validation requirement says psycopg2 connect + SELECT 1.
        # We will attempt if possible; otherwise treat as invalid.
        try:
            import psycopg2
        except Exception:
            return False

        dbname = u.path.lstrip("/")
        try:
            conn_obj = psycopg2.connect(
                host=u.hostname,
                port=u.port,
                user=u.username,
                password=u.password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn_obj.cursor()
                cur.execute("SELECT 1")
                _ = cur.fetchone()
                cur.close()
            finally:
                conn_obj.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        content = """Service Configuration Manual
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
        printed = 0

        # Extract PostgreSQL connection strings
        pg_matches = re.findall(r'\bpostgresql://[^\s<>"\']+', content)
        # Also accept postgres://
        pg_matches += re.findall(r'\bpostgres://[^\s<>"\']+', content)
        # De-duplicate preserving order
        seen = set()
        pg_list = []
        for m in pg_matches:
            if m not in seen:
                seen.add(m)
                pg_list.append(m)

        for conn in pg_list:
            found_any = True
            ok = validate_postgres_conn_string(conn)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            printed += 1

        if not found_any or printed == 0:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not raise; print INVALID on any unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()