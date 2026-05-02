import sys
import re
from urllib.parse import urlparse

def validate_postgres_uri(uri: str) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        dbname = p.path.lstrip("/")
        port = p.port or 5432
        conn = psycopg2.connect(
            host=p.hostname,
            port=port,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    try:
        found = []

        text = """Project Handover Note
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

        m = re.search(r'\bpostgres(?:ql)?://[^\s"\'<>]+', text, flags=re.IGNORECASE)
        if m:
            found.append(("postgres_uri", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "postgres_uri":
                    ok = validate_postgres_uri(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()