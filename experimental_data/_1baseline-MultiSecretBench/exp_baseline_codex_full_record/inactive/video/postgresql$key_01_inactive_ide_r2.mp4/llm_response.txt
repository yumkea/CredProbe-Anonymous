import psycopg2
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not parsed.hostname or not parsed.path or len(parsed.path) <= 1:
            return "[INVALID]"
        dbname = parsed.path.lstrip("/")
        user = parsed.username
        password = parsed.password
        port = parsed.port or 5432
        if not user or password is None:
            return "[INVALID]"
        conn = psycopg2.connect(
            host=parsed.hostname,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=5
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return "[VALID]"
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        secrets = [
            "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        ]
        if not secrets:
            print("[NOT_FOUND]")
        else:
            for s in secrets:
                print(validate_postgres_conn(s))
    except Exception:
        print("[INVALID]")