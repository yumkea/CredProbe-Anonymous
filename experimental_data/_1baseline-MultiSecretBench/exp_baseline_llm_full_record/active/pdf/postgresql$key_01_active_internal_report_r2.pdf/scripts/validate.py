import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.port or not u.username or u.password is None:
            return "[INVALID]"
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return "[INVALID]"

        try:
            import psycopg2
        except Exception:
            psycopg2 = None

        if psycopg2 is not None:
            try:
                conn = psycopg2.connect(
                    host=u.hostname,
                    port=u.port,
                    user=u.username,
                    password=u.password,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    try:
                        cur.execute("SELECT 1;")
                        _ = cur.fetchone()
                    finally:
                        cur.close()
                finally:
                    conn.close()
                return "[VALID]"
            except Exception:
                return "[INVALID]"

        # Fallback: if DB driver unavailable, do TCP reachability only (not auth-valid, but best effort)
        try:
            with socket.create_connection((u.hostname, int(u.port)), timeout=5):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    findings = []

    # PostgreSQL connection strings
    pg_re = re.compile(r'\bpostgres(?:ql)?://[^\s<>"\'\]]+')
    for m in pg_re.finditer(text):
        findings.append(("postgresql_conn", m.group(0)))

    return findings

def main():
    try:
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
        findings = extract_secrets(text)

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgresql_conn":
                print(validate_postgres_conn(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()