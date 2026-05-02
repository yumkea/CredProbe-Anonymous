import re
import sys
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or "postgres"
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not host or not user:
            return False

        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    labels = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    pg_candidates = []
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\']+', text):
        pg_candidates.append(m.group(0).rstrip(").,;"))

    # Deduplicate while preserving order
    seen = set()
    pg_candidates = [s for s in pg_candidates if not (s in seen or seen.add(s))]

    for conn in pg_candidates:
        try:
            ok = validate_postgres_conn(conn, timeout=5.0)
            labels.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID as fallback without raising.
        print("[INVALID]")
        sys.exit(0)