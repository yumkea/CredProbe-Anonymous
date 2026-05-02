import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "fixme", "replace_me", "placeholder", "<placeholder>", "example",
        "test", "testing", "xxx", "xxxx", "password", "pass", "secret", "token", "key"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    v = value.strip()
    if not v:
        return False
    if is_placeholder(v):
        return False
    return len(v) >= 8

def validate_pg_connect(conn_url: str) -> bool:
    try:
        import psycopg2  # allowed
        u = urlparse(conn_url)
        if u.scheme not in ("postgres", "postgresql"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        password = u.password
        if not host or not dbname or not user:
            return False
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
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
    results = []

    # Extracted from file content
    ds_username = "debug_team"
    ds_password = "maiforever"
    ds_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    found_any = True

    # Validate DB connection string (live)
    results.append("[VALID]" if validate_pg_connect(ds_url) else "[INVALID]")

    # Validate username/password as generic secrets (format/placeholder)
    results.append("[VALID]" if validate_generic_secret(ds_username) else "[INVALID]")
    results.append("[VALID]" if validate_generic_secret(ds_password) else "[INVALID]")

    if not found_any or not results:
        print("[NOT_FOUND]")
        return

    sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for safety and exit 0
        print("[INVALID]")