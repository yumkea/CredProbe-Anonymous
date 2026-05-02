import re
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.path or not p.username or p.password is None:
            return "[INVALID]"
        if p.port is None or not (1 <= int(p.port) <= 65535):
            return "[INVALID]"
        dbname = p.path.lstrip("/")
        if not dbname:
            return "[INVALID]"
        # Live validation
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=int(p.port),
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
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        matches = re.findall(r'postgres(?:ql)?://[^\s"\']+', text, flags=re.IGNORECASE)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            print(validate_postgres_conn(m))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()