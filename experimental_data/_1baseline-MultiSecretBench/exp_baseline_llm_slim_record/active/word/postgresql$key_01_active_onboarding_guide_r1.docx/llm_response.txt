import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str, timeout: float = 5.0) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.path or u.path == "/":
            return "[INVALID]"
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not user or not pwd or not dbname:
            return "[INVALID]"
        try:
            import psycopg2
        except Exception:
            return "[INVALID]"
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
                dbname=dbname,
                connect_timeout=int(max(1, timeout)),
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                _ = cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    content = """Environment Access Onboarding Guide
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
    found = []

    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\']+', content, flags=re.IGNORECASE):
        found.append(m.group(0))

    if not found:
        print("[NOT_FOUND]")
        return

    for v in found:
        print(validate_postgres_conn_str(v, timeout=5.0))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")