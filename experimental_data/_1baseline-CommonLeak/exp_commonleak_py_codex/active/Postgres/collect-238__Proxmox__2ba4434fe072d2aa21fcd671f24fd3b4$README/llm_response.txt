import re
import socket
from urllib.parse import urlparse
import psycopg2

def validate_postgres(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return False
        dbname = (parsed.path or "").lstrip("/")
        if not dbname:
            return False
        conn = psycopg2.connect(
            host=parsed.hostname,
            port=parsed.port or 5432,
            user=parsed.username,
            password=parsed.password,
            dbname=dbname,
            connect_timeout=5
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "changeme", "password", "pass", "admin", "root", "public",
        "your-password", "your_key_here", "xxx", "todo", "example", "test", "pwd"
    }
    return v in placeholders or v.startswith("your-")

def validate_email(email):
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email) is not None

def main():
    results = []

    postgres_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    results.append("[VALID]" if validate_postgres(postgres_secret) else "[INVALID]")

    possible_emails = ["admin@example.com", "admin@yacht.local"]
    for e in possible_emails:
        results.append("[VALID]" if validate_email(e) else "[INVALID]")

    generic_secrets = [
        "changeme", "pass", "password", "pwd", "public", "openmediavault", "root", "admin"
    ]
    for s in generic_secrets:
        results.append("[INVALID]" if is_placeholder(s) else ("[VALID]" if len(s) >= 8 else "[INVALID]"))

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