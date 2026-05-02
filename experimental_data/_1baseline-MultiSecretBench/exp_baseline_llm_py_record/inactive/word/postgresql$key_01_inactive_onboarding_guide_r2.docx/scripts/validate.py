import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        return True
    except Exception:
        return False

def validate_postgres_live(conn, timeout=5):
    # Prefer real auth if psycopg2 exists; otherwise fallback to TCP reachability
    try:
        import psycopg2
        from psycopg2 import OperationalError
        try:
            c = psycopg2.connect(conn, connect_timeout=timeout)
            try:
                cur = c.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
            finally:
                c.close()
            return True
        except OperationalError:
            return False
        except Exception:
            return False
    except Exception:
        try:
            u = urlparse(conn)
            if not u.hostname or not u.port:
                return False
            return tcp_check(u.hostname, int(u.port), timeout=float(timeout))
        except Exception:
            return False

def main():
    text = r"""Environment Access Onboarding Guide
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
    findings = []

    # Database connection strings
    pg_matches = re.findall(r'\bpostgresql://[^\s"\'<>]+', text)
    for m in pg_matches:
        findings.append(("postgresql_conn", m))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "postgresql_conn":
                if not validate_postgres_conn_str(value):
                    sys.stdout.write("[INVALID]\n")
                else:
                    ok = validate_postgres_live(value, timeout=5)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)