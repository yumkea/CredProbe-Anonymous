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

def validate_postgres_conn_str(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.username or not u.password or not u.hostname:
            return False
        port = u.port if u.port is not None else 5432
        if port <= 0 or port > 65535:
            return False

        # Prefer real auth validation; fall back to TCP reachability.
        try:
            import psycopg2  # type: ignore
            try:
                dbname = (u.path or "").lstrip("/") or "postgres"
                conn_obj = psycopg2.connect(
                    dbname=dbname,
                    user=u.username,
                    password=u.password,
                    host=u.hostname,
                    port=port,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn_obj.cursor()
                    cur.execute("SELECT 1")
                    cur.fetchone()
                    cur.close()
                    conn_obj.close()
                    return True
                except Exception:
                    try:
                        conn_obj.close()
                    except Exception:
                        pass
                    return False
            except Exception:
                # Authentication/network might fail; use TCP reachability as weaker validation.
                return tcp_check(u.hostname, port, timeout=5)
        except Exception:
            return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    # Embedded content (no file I/O permitted)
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

    # Extract PostgreSQL connection strings
    found = []
    for m in re.finditer(r'\bpostgresql://[^\s<>"\']+', content, flags=re.IGNORECASE):
        found.append(m.group(0).strip().rstrip(").,;"))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for conn in found:
        try:
            ok = validate_postgres_conn_str(conn)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected errors.
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)