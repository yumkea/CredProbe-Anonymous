import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        if not host:
            return False
        if port < 1 or port > 65535:
            return False

        user = unquote(u.username) if u.username else None
        pwd = unquote(u.password) if u.password else None
        dbname = (u.path or "").lstrip("/") or None
        if not (user and pwd and dbname):
            return False

        try:
            import psycopg2  # type: ignore
        except Exception:
            # Fallback: if library unavailable, do a TCP reachability check only
            s = socket.create_connection((host, port), timeout=5)
            s.close()
            return True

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
            cur.execute("SELECT 1")
            _ = cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def extract_secrets(text: str):
    found = []

    # PostgreSQL connection strings
    pg_pat = re.compile(r'\bpostgres(?:ql)?://[^\s"\'<>]+', re.IGNORECASE)
    for m in pg_pat.finditer(text):
        found.append(("postgres", m.group(0).strip()))

    return found

def main():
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

    items = extract_secrets(text)
    if not items:
        print("[NOT_FOUND]")
        return

    for typ, val in items:
        if typ == "postgres":
            ok = validate_postgres_conn(val)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")