import sys
import re
import socket
from urllib.parse import urlparse

try:
    import psycopg2
except Exception:
    psycopg2 = None


def validate_postgres_conn(conn_str: str) -> bool:
    try:
        if psycopg2 is None:
            return False
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or u.port is None:
            return False
        dbname = (u.path or "").lstrip("/") or "postgres"
        conn = psycopg2.connect(
            dbname=dbname,
            user=u.username or "",
            password=u.password or "",
            host=u.hostname,
            port=u.port,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False


def main():
    text = """Project Handover Note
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
    findings = []

    pg_matches = re.findall(r'\bpostgres(?:ql)?://[^\s<>"\')]+', text, flags=re.IGNORECASE)
    for m in pg_matches:
        findings.append(("postgres_conn", m.strip()))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        ok = False
        if kind == "postgres_conn":
            ok = validate_postgres_conn(value)
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)