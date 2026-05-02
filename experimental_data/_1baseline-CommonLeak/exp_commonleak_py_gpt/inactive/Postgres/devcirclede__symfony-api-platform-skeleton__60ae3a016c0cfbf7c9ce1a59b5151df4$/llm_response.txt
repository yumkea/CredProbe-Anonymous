import re
import socket
import base64
from urllib.parse import urlparse, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if v.startswith("your_") or v.endswith("_here"):
        return True
    if v in ("password", "secret", "token", "key"):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if not val or is_placeholder(val):
        return False
    v = val.strip().strip('"').strip("'")
    if len(v) < 8:
        return False
    if re.fullmatch(r"[0-9a-f]{32,64}", v, re.IGNORECASE):
        return True
    if re.fullmatch(r"[A-Za-z0-9+/=_\-]{8,}", v):
        return True
    return True

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(url: str) -> bool:
    try:
        import psycopg2
    except Exception:
        return False

    try:
        u = url.strip().strip('"').strip("'")
        parsed = urlparse(u)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        host = parsed.hostname
        port = parsed.port or 5432
        dbname = (parsed.path or "").lstrip("/") or None
        user = unquote(parsed.username) if parsed.username else None
        password = unquote(parsed.password) if parsed.password else None

        if not host or not user:
            return False

        if not tcp_connect(host, int(port), timeout=5.0):
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=host,
                port=int(port),
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=5,
                sslmode="prefer",
            )
            conn.set_session(readonly=True, autocommit=True)
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = 0

    # Extracted from file
    APP_SECRET = "08300d857c9508b6cfdefb7789e4e836"
    DATABASE_URL = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'

    # Validate APP_SECRET as generic secret
    found += 1
    try:
        print("[VALID]" if validate_generic_secret(APP_SECRET) else "[INVALID]")
    except Exception:
        print("[INVALID]")

    # Validate PostgreSQL connection string by real connection + SELECT 1
    found += 1
    try:
        print("[VALID]" if validate_postgres_conn(DATABASE_URL) else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, comply with label rules
        print("[INVALID]")