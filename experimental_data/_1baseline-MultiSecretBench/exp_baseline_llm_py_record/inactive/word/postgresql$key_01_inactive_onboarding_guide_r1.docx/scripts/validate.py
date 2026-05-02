import sys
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
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or u.port is None:
            return False
        if not u.username or u.password is None:
            return False
        # Live validation preference: attempt psycopg2 connect if available; else TCP reachability.
        try:
            import psycopg2  # type: ignore
            try:
                c = psycopg2.connect(
                    host=u.hostname,
                    port=u.port,
                    dbname=(u.path or "").lstrip("/") or None,
                    user=u.username,
                    password=u.password,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = c.cursor()
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                    cur.close()
                finally:
                    c.close()
                return True
            except Exception:
                return False
        except Exception:
            return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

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
        found = []

        # PostgreSQL connection string
        m = re.search(r"\b(postgresql|postgres)://[^\s]+", text)
        if m:
            found.append(("postgres", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "postgres":
                    ok = validate_postgres_conn_string(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()