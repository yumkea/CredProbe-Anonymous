import re
import sys
from urllib.parse import urlparse
import psycopg2

def validate_postgres(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username or u.password is None or not u.path or u.path == "/":
            return False

        host = u.hostname
        port = u.port or 5432
        dbname = u.path.lstrip("/")
        user = u.username
        password = u.password

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def find_secrets(text: str):
    found = []

    # Database connection strings (PostgreSQL)
    for m in re.finditer(r'\bpostgresql://[^\s"\'<>]+|\bpostgres://[^\s"\'<>]+', text):
        found.append(("postgres", m.group(0)))

    return found

def main():
    text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

    items = find_secrets(text)
    if not items:
        print("[NOT_FOUND]")
        return

    for kind, value in items:
        try:
            if kind == "postgres":
                ok = validate_postgres(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; also must not print [ERROR]
        print("[INVALID]")
        sys.exit(0)