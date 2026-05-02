import re
import sys
from urllib.parse import urlparse

def validate_postgres_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else 5432
        if not (1 <= int(port) <= 65535):
            return False
        if p.username is None or p.password is None:
            return False
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return False

        try:
            import psycopg2  # type: ignore
        except Exception:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=p.hostname,
                port=port,
                user=p.username,
                password=p.password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            return True
        except Exception:
            return False
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def extract_secrets(text: str):
    found = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        found.append(("postgres_uri", m.group(1).strip()))
    return found

def main():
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
    secrets = extract_secrets(text)
    if not secrets:
        print("[NOT_FOUND]")
        return

    for kind, value in secrets:
        try:
            if kind == "postgres_uri":
                print("[VALID]" if validate_postgres_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)