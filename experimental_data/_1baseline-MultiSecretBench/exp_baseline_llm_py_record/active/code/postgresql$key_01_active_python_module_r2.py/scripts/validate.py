import re
import socket
from urllib.parse import urlparse, unquote

LEAKED_SECRET = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

def validate_postgres_conn_str(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        if not u.path or u.path == "/":
            return False
        dbname = u.path.lstrip("/")
        if not dbname:
            return False
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not user or not password:
            return False

        try:
            import psycopg2
            conn = psycopg2.connect(
                dbname=dbname,
                user=user,
                password=password,
                host=u.hostname,
                port=port,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                _ = cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        found = []
        if re.search(r"\bpostgres(?:ql)?://", LEAKED_SECRET):
            found.append(("postgres", LEAKED_SECRET))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_postgres_conn_str(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()