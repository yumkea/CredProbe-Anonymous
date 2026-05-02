import re
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "example", "sample", "testkey",
        "xxx", "xxxxxxxx", "<placeholder>", "placeholder", "replace_me", "fake"
    ]
    if low in placeholders:
        return True
    if any(low.startswith(p) for p in ["your_", "my_", "insert_", "replace_"]):
        return True
    if re.fullmatch(r"x+", low) is not None:
        return True
    return False

def validate_postgres_url(url: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2  # allowed
        p = urlparse(url.strip())
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = unquote(p.username or "")
        password = unquote(p.password or "")
        dbname = (p.path or "").lstrip("/")
        if not host or not user or not password or not dbname:
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    try:
        v = val.strip().strip('"').strip("'")
        if not v or len(v) < 8:
            return False
        if is_placeholder(v):
            return False
        return True
    except Exception:
        return False

def validate_numeric_api_key(val: str) -> bool:
    try:
        v = val.strip().strip('"').strip("'")
        if not re.fullmatch(r"\d{9,20}", v):
            return False
        if is_placeholder(v):
            return False
        return True
    except Exception:
        return False

def validate_api_secret(val: str) -> bool:
    try:
        v = val.strip().strip('"').strip("'")
        if is_placeholder(v):
            return False
        if len(v) < 12:
            return False
        if not re.fullmatch(r"[A-Za-z0-9_\-]{12,}", v):
            return False
        return True
    except Exception:
        return False

def main():
    results = []

    # Extracted from file content (hardcoded, no file I/O)
    SQL_URL = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/ydumjrcw"
    CLOUD_NAME = "paulsg10"
    API_KEY = "721966153875552"
    API_SECRET = "oaH3O93G_GGRneNJcp2c975OTiI"

    # Database: PostgreSQL connection string (live validation)
    results.append("[VALID]" if validate_postgres_url(SQL_URL) else "[INVALID]")

    # Generic secret-like values (format checks)
    # CLOUD_NAME: treat as generic credential-ish name; validate as non-placeholder string >= 8
    results.append("[VALID]" if validate_generic_secret(CLOUD_NAME) else "[INVALID]")

    # API_KEY: numeric key format check
    results.append("[VALID]" if validate_numeric_api_key(API_KEY) else "[INVALID]")

    # API_SECRET: token-ish format check
    results.append("[VALID]" if validate_api_secret(API_SECRET) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; on unexpected error, output INVALID and exit 0.
        print("[INVALID]")