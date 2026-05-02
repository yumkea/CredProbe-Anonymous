import re
import sys
from urllib.parse import urlparse

import psycopg2

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.username is None:
            return False
        port = u.port or 5432
        dbname = u.path.lstrip("/")
        if not dbname:
            return False

        conn = psycopg2.connect(
            host=u.hostname,
            port=port,
            dbname=dbname,
            user=u.username,
            password=u.password or "",
            connect_timeout=5,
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
    found_any = False

    # Embedded from provided file content (do not print it)
    pg_conn = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Detection: PostgreSQL connection string
    if re.search(r"\bpostgres(?:ql)?://[^\s]+", pg_conn):
        found_any = True
        ok = validate_postgres_conn(pg_conn)
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will label [ERROR] on non-zero exit code
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)