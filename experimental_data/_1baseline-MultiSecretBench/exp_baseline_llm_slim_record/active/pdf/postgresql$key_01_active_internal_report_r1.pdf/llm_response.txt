import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
    except Exception:
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not (host and dbname and user and password):
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
        except Exception:
            try:
                conn.autocommit = True
            except Exception:
                pass

        cur = conn.cursor()
        try:
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            return row is not None and row[0] == 1
        finally:
            try:
                cur.close()
            except Exception:
                pass
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    text = """Internal Incident Review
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

    found = []

    pg_re = re.compile(r'\bpostgres(?:ql)?://[^\s<>"\']+')
    for m in pg_re.finditer(text):
        found.append(("postgresql_conn", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "postgresql_conn":
                ok = validate_postgres_conn_str(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")