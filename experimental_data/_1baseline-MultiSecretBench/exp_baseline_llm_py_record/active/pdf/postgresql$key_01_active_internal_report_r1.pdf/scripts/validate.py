import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(url: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        u = urlparse(url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not (host and user and password and dbname):
            return False

        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            return row is not None and row[0] == 1
        finally:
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
    try:
        found = []
        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\']+', text, re.IGNORECASE):
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for conn_str in found:
            try:
                ok = validate_postgres_conn(conn_str, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()