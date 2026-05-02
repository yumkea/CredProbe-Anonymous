import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn_str(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username or u.password is None:
            return False
        port = u.port if u.port is not None else 5432
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False

        try:
            import psycopg2  # type: ignore
        except Exception:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=u.hostname,
                port=port,
                user=u.username,
                password=u.password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            return True
        except Exception:
            return False
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        content = """Service Configuration Manual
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
        found = []

        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\')]+', content, flags=re.IGNORECASE):
            found.append(m.group(0))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for s in found:
            ok = validate_postgres_conn_str(s)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()