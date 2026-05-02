import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str, timeout=5):
    try:
        import psycopg2
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        conn = psycopg2.connect(
            dbname=(parsed.path or "").lstrip("/") or None,
            user=parsed.username,
            password=parsed.password,
            host=parsed.hostname,
            port=parsed.port or 5432,
            connect_timeout=timeout,
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def detect_secrets(text):
    found = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        val = m.group(1).strip()
        if val.startswith("postgresql://") or val.startswith("postgres://"):
            found.append(("postgres", val))
    return found

def main():
    file_content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    try:
        items = detect_secrets(file_content)
        if not items:
            print("[NOT_FOUND]")
            return
        for typ, value in items:
            if typ == "postgres":
                print("[VALID]" if validate_postgres_conn(value, timeout=5) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()