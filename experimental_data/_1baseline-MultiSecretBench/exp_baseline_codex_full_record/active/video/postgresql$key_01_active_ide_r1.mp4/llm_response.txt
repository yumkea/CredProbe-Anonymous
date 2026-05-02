import socket
from urllib.parse import urlparse
import psycopg2

def validate_postgres(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return False

        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()

        conn = psycopg2.connect(
            host=p.hostname,
            port=port,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        secrets = [
            "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        ]

        if not secrets:
            print("[NOT_FOUND]")
        else:
            for s in secrets:
                if validate_postgres(s):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")