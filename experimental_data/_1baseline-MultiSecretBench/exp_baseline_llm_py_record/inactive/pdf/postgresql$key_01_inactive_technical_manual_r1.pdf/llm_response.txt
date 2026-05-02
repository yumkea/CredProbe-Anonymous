import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_postgres_conn(conn_str):
    # Live validation: attempt actual DB connection + SELECT 1 if psycopg2 available; otherwise TCP check
    try:
        import psycopg2  # type: ignore
        try:
            conn = psycopg2.connect(conn_str, connect_timeout=5)
            try:
                cur = conn.cursor()
                try:
                    cur.execute("SELECT 1;")
                    cur.fetchone()
                    return True
                finally:
                    try:
                        cur.close()
                    except Exception:
                        pass
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            return False
    except Exception:
        # Fallback to TCP connectivity check
        try:
            u = urlparse(conn_str)
            host = u.hostname
            port = u.port or 5432
            if not host:
                return False
            return tcp_check(host, port, timeout=5)
        except Exception:
            return False

def extract_secrets(text):
    found = []
    # PostgreSQL URI
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"<>()]+', text, flags=re.IGNORECASE):
        found.append(("postgres", m.group(0)))
    return found

def main():
    text = """Service Configuration Manual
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
    secrets = extract_secrets(text)
    if not secrets:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in secrets:
        try:
            if kind == "postgres":
                ok = validate_postgres_conn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on unexpected failure
        sys.stdout.write("[INVALID]\n")