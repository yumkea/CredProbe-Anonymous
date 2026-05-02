import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "api_key"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_generic_secret(value: str) -> bool:
    if not value or is_placeholder(value):
        return False
    return len(value) >= 8

def validate_postgres_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = p.username
        pwd = p.password
        db = p.path.lstrip("/") if p.path else ""
        if not (host and user and pwd and db):
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
                dbname=db,
                connect_timeout=int(timeout),
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    results = []
    try:
        app_secret = "08300d857c9508b6cfdefb7789e4e836"
        database_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

        if validate_generic_secret(app_secret):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        if validate_postgres_url(database_url):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()