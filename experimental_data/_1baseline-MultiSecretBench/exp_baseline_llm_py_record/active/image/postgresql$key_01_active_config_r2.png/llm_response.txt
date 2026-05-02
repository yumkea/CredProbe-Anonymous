import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn_str(conn_str: str) -> bool:
    try:
        import psycopg2
    except Exception:
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username:
            return False

        dbname = (u.path or "").lstrip("/") or "postgres"
        port = u.port or 5432
        connect_timeout = 5

        conn = psycopg2.connect(
            host=u.hostname,
            port=port,
            user=u.username,
            password=u.password or "",
            dbname=dbname,
            connect_timeout=connect_timeout,
            sslmode="prefer",
        )
        try:
            conn.autocommit = True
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

def main():
    found = []

    content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
    if m:
        found.append(("postgres_conn", m.group(1).strip()))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "postgres_conn":
                ok = validate_postgres_conn_str(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass