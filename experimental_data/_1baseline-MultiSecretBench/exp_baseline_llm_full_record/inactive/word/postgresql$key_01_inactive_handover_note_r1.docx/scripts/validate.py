import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = u.username
        pwd = u.password
        dbname = (u.path or "").lstrip("/") or None
        if not (host and user and pwd and dbname):
            return False

        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                try:
                    cur.execute("SELECT 1")
                    row = cur.fetchone()
                    return row is not None and row[0] == 1
                finally:
                    cur.close()
            finally:
                conn.close()
        except Exception:
            try:
                s = socket.create_connection((host, port), timeout=5)
                try:
                    return False
                finally:
                    s.close()
            except Exception:
                return False
    except Exception:
        return False

def main():
    try:
        content = """Project Handover Note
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

        pg_pat = re.compile(r'\bpostgres(?:ql)?://[^\s"\'<>]+', re.IGNORECASE)
        for m in pg_pat.finditer(content):
            found.append(("postgres", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "postgres":
                    ok = validate_postgres_conn(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()