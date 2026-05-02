import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "token", "api_key"
    }
    return s in placeholders

def validate_postgres_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=p.port,
                user=p.username,
                password=p.password,
                dbname=(p.path or "").lstrip("/") or None,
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
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if value is None:
        return False
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_db_tcp(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        if validate_postgres_url(jdbc_url):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        # Generic secret-like defaults/fields with concrete values found
        generic_candidates = [
            "TestPass123!",  # password in JDBC URL
        ]
        for g in generic_candidates:
            results.append("[VALID]" if validate_generic_secret(g) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")