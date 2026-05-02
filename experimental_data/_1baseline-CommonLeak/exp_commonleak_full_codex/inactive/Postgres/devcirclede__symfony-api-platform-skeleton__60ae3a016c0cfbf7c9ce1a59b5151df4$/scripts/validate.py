import re
import base64
import json
from urllib.parse import urlparse
import psycopg2

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "secret", "token", "apikey", "api_key"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    return len(v) >= 8

def validate_postgres_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        conn = psycopg2.connect(url, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

def main():
    results = []

    app_secret = "08300d857c9508b6cfdefb7789e4e836"
    database_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Generic secret detection/validation
    results.append("[VALID]" if validate_generic_secret(app_secret) else "[INVALID]")

    # PostgreSQL credential live validation
    results.append("[VALID]" if validate_postgres_url(database_url) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")