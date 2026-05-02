import re
import sys
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        import psycopg2
        import psycopg2.errors
    except Exception:
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/") or None
        if not host or not user or password is None or not dbname:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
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

    leaked_secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Detect Postgres connection string
    if re.search(r"\bpostgres(?:ql)?://[^\s'\"<>]+", leaked_secret):
        found_any = True
        try:
            ok = validate_postgres_conn(leaked_secret)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the single implied finding if any, else NOT_FOUND.
        # Here we have a known candidate; treat as invalid.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)