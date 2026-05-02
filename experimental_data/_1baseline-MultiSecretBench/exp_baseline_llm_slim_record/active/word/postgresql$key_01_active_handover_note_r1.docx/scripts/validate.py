import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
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
        user = u.username
        password = u.password
        if not (host and dbname and user and password):
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []
    text = r"""Project Handover Note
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
    pg_matches = re.findall(r'\bpostgresql://[^\s"\'<>]+', text)
    pg_matches += re.findall(r'\bpostgres://[^\s"\'<>]+', text)
    seen = set()
    for m in pg_matches:
        if m not in seen:
            seen.add(m)
            findings.append(("postgres", m))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "postgres":
                ok = validate_postgres_conn(value)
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