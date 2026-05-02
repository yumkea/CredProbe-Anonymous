import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "testkey", "sample", "dummy", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_postgres_url(url: str) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        conn = psycopg2.connect(url, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        _ = cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def validate_cloudinary_api_key(v: str) -> bool:
    return bool(re.fullmatch(r"\d{10,20}", v or ""))

def validate_cloudinary_api_secret(v: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_\-]{20,64}", v or "")) and not is_placeholder(v)

def safe_tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        sql_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/ydumjrcw"
        cloud_name = "paulsg10"
        api_key = "721966153875552"
        api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

        # PostgreSQL live validation
        pg_valid = validate_postgres_url(sql_url)
        results.append("[VALID]" if pg_valid else "[INVALID]")

        # Generic secret checks for API_KEY / API_SECRET
        results.append("[VALID]" if validate_cloudinary_api_key(api_key) and validate_generic_secret(api_key) else "[INVALID]")
        results.append("[VALID]" if validate_cloudinary_api_secret(api_secret) and validate_generic_secret(api_secret) else "[INVALID]")

        # CLOUD_NAME is not a secret/PII target by itself; do not report.

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; output INVALID on unexpected errors
        print("[INVALID]")