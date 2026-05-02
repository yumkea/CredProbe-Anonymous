import socket
from urllib.parse import urlparse

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "", "x", "xx", "xxx", "test", "example", "changeme", "your_key_here",
        "your_api_key_here", "todo", "<placeholder>", "placeholder", "null", "none"
    }
    return v in placeholders

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=p.port,
                user=p.username,
                password=p.password,
                dbname=p.path.lstrip("/"),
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

def validate_generic_secret(value):
    try:
        if value is None:
            return False
        v = str(value).strip()
        if len(v) < 8:
            return False
        if is_placeholder(v):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        results.append("[VALID]" if validate_postgres_conn(jdbc_url) else "[INVALID]")

        generic_secret = "TestPass123!"
        results.append("[VALID]" if validate_generic_secret(generic_secret) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")