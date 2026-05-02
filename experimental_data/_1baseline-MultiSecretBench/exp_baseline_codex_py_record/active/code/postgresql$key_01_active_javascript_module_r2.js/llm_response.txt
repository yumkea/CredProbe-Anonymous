import psycopg2
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.path:
            return False
        dbname = parsed.path.lstrip("/")
        if not dbname:
            return False
        conn = psycopg2.connect(
            dbname=dbname,
            user=parsed.username,
            password=parsed.password,
            host=parsed.hostname,
            port=parsed.port or 5432,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if validate_postgres_conn(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")