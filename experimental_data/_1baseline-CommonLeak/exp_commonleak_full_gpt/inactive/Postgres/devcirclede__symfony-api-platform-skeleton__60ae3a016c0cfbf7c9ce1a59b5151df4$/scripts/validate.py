import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "example", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "password", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "secret" in v or "token" in v or "password" in v):
        return True
    if v.startswith("example_") or v.endswith("_example"):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if not val or is_placeholder(val):
        return False
    if len(val.strip()) < 8:
        return False
    return True

def validate_postgres_url_live(url: str, timeout_s: float = 5.0) -> bool:
    try:
        import psycopg2
        import psycopg2.extensions
        import psycopg2.errors
    except Exception:
        return False

    u = url.strip().strip('"').strip("'")
    parsed = urlparse(u)
    if parsed.scheme not in ("postgresql", "postgres", "postgresql+psycopg2", "postgres+psycopg2"):
        return False
    host = parsed.hostname
    port = parsed.port or 5432
    user = parsed.username
    password = parsed.password
    dbname = (parsed.path or "").lstrip("/") or None
    if not host or not user or password is None or not dbname:
        return False

    # Ensure network timeout
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=int(max(1, timeout_s)),
            sslmode="prefer",
        )
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        row = cur.fetchone()
        cur.close()
        conn.close()
        return row is not None and row[0] == 1
    except Exception:
        return False

def main():
    # Embedded extracted values from provided file content
    app_secret = "08300d857c9508b6cfdefb7789e4e836"
    database_url = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'

    found_any = False
    outputs = []

    # Generic secret: APP_SECRET
    found_any = True
    try:
        outputs.append("[VALID]" if validate_generic_secret(app_secret) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Database: PostgreSQL connection string
    found_any = True
    try:
        outputs.append("[VALID]" if validate_postgres_url_live(database_url, timeout_s=5.0) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]; ensure exit code 0 and conservative output
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)