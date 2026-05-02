import sys
import re
from urllib.parse import urlparse

def validate_postgres_conn(conn_str, timeout=5):
    try:
        import psycopg2
        dsn = conn_str
        conn = psycopg2.connect(dsn=dsn, connect_timeout=timeout)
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
        content = """Internal Incident Review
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

        # Detect PostgreSQL connection strings
        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"<>()]+', content):
            conn = m.group(0).rstrip('.,;:)')
            found.append(("postgres", conn))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "postgres":
                parsed = urlparse(val)
                ok_format = (
                    parsed.scheme in ("postgres", "postgresql")
                    and parsed.hostname is not None
                    and parsed.path not in (None, "", "/")
                    and parsed.username is not None
                    and parsed.password is not None
                )
                if not ok_format:
                    sys.stdout.write("[INVALID]\n")
                    continue
                ok = validate_postgres_conn(val, timeout=5)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()