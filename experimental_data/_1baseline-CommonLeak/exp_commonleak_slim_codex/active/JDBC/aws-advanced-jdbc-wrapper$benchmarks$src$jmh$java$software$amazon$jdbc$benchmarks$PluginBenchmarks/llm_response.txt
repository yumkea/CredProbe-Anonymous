import re
from urllib.parse import urlparse
import psycopg2

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "secret", "token", "apikey", "api_key"
    }
    return v in placeholders or v.startswith("your_")

def validate_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname:
            return "[INVALID]"
        if is_placeholder(p.password):
            return "[INVALID]"
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return "[INVALID]"
        conn = psycopg2.connect(
            host=p.hostname,
            port=port,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return "[VALID]"
        finally:
            conn.close()
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    conn_str = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    if re.search(r'^(postgresql|postgres)://', conn_str):
        findings.append(validate_postgres_conn(conn_str))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")