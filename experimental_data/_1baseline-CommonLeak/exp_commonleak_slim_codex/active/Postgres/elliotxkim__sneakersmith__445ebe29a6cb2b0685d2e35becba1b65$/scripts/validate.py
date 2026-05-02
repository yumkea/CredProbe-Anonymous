import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url):
    try:
        p = urlparse(url.strip())
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port or 5432
        try:
            import psycopg2
            conn = psycopg2.connect(
                dbname=(p.path or "").lstrip("/") or None,
                user=p.username,
                password=p.password,
                host=p.hostname,
                port=port,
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

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "undefined"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_generic_secret(v):
    try:
        if not v or is_placeholder(v):
            return False
        return len(v.strip()) >= 8
    except Exception:
        return False

def main():
    results = []
    try:
        sql_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

        # Detect and validate PostgreSQL connection string
        if re.match(r"^\s*postgres(?:ql)?://", sql_url):
            results.append("[VALID]" if validate_postgres_url(sql_url) else "[INVALID]")

        # Detect and validate generic secret key/value (API_SECRET)
        if api_secret:
            results.append("[VALID]" if validate_generic_secret(api_secret) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; print INVALID on runtime issue
        print("[INVALID]")

if __name__ == "__main__":
    main()