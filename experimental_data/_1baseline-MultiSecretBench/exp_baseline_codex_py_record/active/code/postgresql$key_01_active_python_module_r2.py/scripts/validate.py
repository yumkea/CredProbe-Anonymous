import psycopg2
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path or not p.username:
            return False
        dbname = p.path.lstrip("/")
        if not dbname:
            return False
        conn = psycopg2.connect(
            host=p.hostname,
            port=p.port or 5432,
            user=p.username,
            password=p.password or "",
            dbname=dbname,
            connect_timeout=5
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

if __name__ == "__main__":
    results = []
    try:
        leaked = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        if leaked:
            results.append("[VALID]" if validate_postgres_conn(leaked) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")