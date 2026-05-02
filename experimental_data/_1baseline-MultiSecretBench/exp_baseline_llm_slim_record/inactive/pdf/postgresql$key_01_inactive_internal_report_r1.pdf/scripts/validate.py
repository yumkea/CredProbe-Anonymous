import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        import psycopg2
        import psycopg2.errors
    except Exception:
        return False
    try:
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            conn.set_session(readonly=True, autocommit=True)
        except Exception:
            pass
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = r"""Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: inactive
Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        candidates = []

        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s"<>]+', text, flags=re.IGNORECASE):
            candidates.append(m.group(0).strip().rstrip(').,;'))

        validated_any = False
        for conn in candidates:
            # Basic parse sanity
            try:
                u = urlparse(conn)
                if u.scheme not in ("postgres", "postgresql") or not u.hostname or u.username is None or u.password is None:
                    continue
            except Exception:
                continue

            validated_any = True
            if validate_postgres_conn(conn):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not validated_any:
            print("[NOT_FOUND]")

    except Exception:
        # Must not crash; output INVALID if something unexpected happens
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)