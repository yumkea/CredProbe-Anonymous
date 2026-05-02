import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "todo", "changeme", "your_key_here", "your_api_key_here",
        "<placeholder>", "example", "test", "password", "secret"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_generic_secret(value: str) -> str:
    try:
        if not value or is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_postgres_url(url: str, timeout: int = 5) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return "[INVALID]"
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=port,
                user=p.username,
                password=p.password,
                dbname=dbname,
                connect_timeout=timeout
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    app_secret = "08300d857c9508b6cfdefb7789e4e836"
    database_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    findings.append(validate_generic_secret(app_secret))
    findings.append(validate_postgres_url(database_url))

    if findings:
        for r in findings:
            print(r)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")