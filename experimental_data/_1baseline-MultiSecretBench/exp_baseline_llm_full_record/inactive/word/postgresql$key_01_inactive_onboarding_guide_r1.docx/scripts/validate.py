import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        import psycopg2
        dsn = conn_str
        # psycopg2 doesn't accept "postgresql://" universally; normalize
        if dsn.startswith("postgresql://"):
            dsn = "postgres://" + dsn[len("postgresql://"):]
        conn = psycopg2.connect(dsn=dsn, connect_timeout=5)
        try:
            conn.autocommit = True
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1")
                _ = cur.fetchone()
            finally:
                cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Environment Access Onboarding Guide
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

        # Detect PostgreSQL connection string
        pg_re = re.compile(r'\b(postgresql|postgres)://[^\s"\'<>]+', re.IGNORECASE)
        for m in pg_re.finditer(text):
            url = m.group(0).strip().rstrip(").,;")
            # basic sanity parse
            p = urlparse(url)
            if p.scheme.lower() in ("postgresql", "postgres") and p.hostname and p.path and (p.username is not None) and (p.password is not None):
                found.append(("postgres", url))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "postgres":
                ok = validate_postgres_conn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; on any unexpected error, emit INVALID for a conservative outcome
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()