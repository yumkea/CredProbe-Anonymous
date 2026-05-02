import re
from urllib.parse import urlparse

def validate_postgres_conn(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        port = p.port if p.port else 5432
        if not (1 <= int(port) <= 65535):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        matches = re.findall(r'postgres(?:ql)?://[^\s"\'<>]+', content, flags=re.IGNORECASE)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for m in matches:
                print("[VALID]" if validate_postgres_conn(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")