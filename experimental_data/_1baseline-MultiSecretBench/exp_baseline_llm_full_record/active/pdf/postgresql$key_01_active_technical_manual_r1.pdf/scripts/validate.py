import sys
import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not (host and user and password and dbname):
            return False

        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=int(timeout),
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                row = cur.fetchone()
                cur.close()
                conn.close()
                return row is not None and row[0] == 1
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
                return False
        except Exception:
            try:
                with socket.create_connection((host, port), timeout=timeout):
                    return True
            except Exception:
                return False
    except Exception:
        return False

def main():
    found = []

    text = """Service Configuration Manual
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

    m = re.search(r'\b(postgresql://[^\s"\'<>]+)', text)
    if m:
        found.append(("postgres", m.group(1)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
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
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)