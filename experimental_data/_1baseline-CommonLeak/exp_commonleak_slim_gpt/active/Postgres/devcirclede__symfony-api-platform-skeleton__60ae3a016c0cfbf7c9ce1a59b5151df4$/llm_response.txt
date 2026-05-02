import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "xxxx", "todo", "<placeholder>", "placeholder",
        "example", "test", "sample", "default", "password", "pass", "secret", "token", "key"
    ]
    if any(p in v for p in placeholders):
        if v in {"testuser", "testpass", "testpass123", "testpass123!", "testdb"}:
            return True
    return False

def validate_generic_secret(value: str) -> bool:
    v = value.strip().strip('"').strip("'")
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_connection(url: str) -> bool:
    try:
        import psycopg2  # allowed
        conn = psycopg2.connect(url, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def parse_and_validate_database_url(db_url: str):
    u = db_url.strip().strip('"').strip("'")
    parsed = urlparse(u)
    if parsed.scheme not in {"postgresql", "postgres"}:
        return None

    host = parsed.hostname
    port = parsed.port or 5432
    user = parsed.username or ""
    pwd = parsed.password or ""

    # If host/port unreachable, definitely not usable
    if not host or not tcp_check(host, port, timeout=5.0):
        return False

    # Try real auth if library available
    ok = validate_postgres_connection(u)
    return ok

def main():
    found = []

    APP_SECRET = "08300d857c9508b6cfdefb7789e4e836"
    DATABASE_URL = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Detect: APP_SECRET as generic secret (non-placeholder)
    if APP_SECRET and re.fullmatch(r"[A-Fa-f0-9]{32,64}", APP_SECRET.strip()):
        found.append(("generic_secret", APP_SECRET))
    elif APP_SECRET:
        found.append(("generic_secret", APP_SECRET))

    # Detect: DATABASE_URL Postgres
    if DATABASE_URL and ("postgresql://" in DATABASE_URL or "postgres://" in DATABASE_URL):
        found.append(("postgres_url", DATABASE_URL))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    outputs = []
    for kind, val in found:
        try:
            if kind == "postgres_url":
                res = parse_and_validate_database_url(val)
                outputs.append("[VALID]" if res else "[INVALID]")
            elif kind == "generic_secret":
                outputs.append("[VALID]" if validate_generic_secret(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")