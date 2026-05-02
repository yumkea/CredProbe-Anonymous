import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> bool:
    u = urlparse(conn_str)
    if u.scheme not in ("postgresql", "postgres"):
        return False
    host = u.hostname
    port = u.port or 5432
    user = unquote(u.username or "")
    pwd = unquote(u.password or "")
    dbname = (u.path or "").lstrip("/")
    if not host or not user or not pwd or not dbname:
        return False

    try:
        import psycopg2
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def detect_targets(text: str):
    found = []

    pg_re = re.compile(r'\bpostgresql:\/\/[^\s"\'<>]+', re.IGNORECASE)
    for m in pg_re.finditer(text):
        found.append(("postgres_conn", m.group(0)))

    return found

def main():
    text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    targets = detect_targets(text)
    if not targets:
        print("[NOT_FOUND]")
        return

    for kind, value in targets:
        try:
            if kind == "postgres_conn":
                ok = validate_postgres_conn(value, timeout=5.0)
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