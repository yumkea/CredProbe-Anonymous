import re
import sys
from urllib.parse import urlparse
import psycopg2

def validate_postgres_conn(conn_str: str) -> str:
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not parsed.hostname or not parsed.path:
            return "[INVALID]"
        dbname = parsed.path.lstrip("/")
        if not dbname:
            return "[INVALID]"
        conn = psycopg2.connect(
            dbname=dbname,
            user=parsed.username,
            password=parsed.password,
            host=parsed.hostname,
            port=parsed.port or 5432,
            connect_timeout=5
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'"""
        matches = re.findall(r"postgres(?:ql)?://[^\\s'\"`]+", content, flags=re.IGNORECASE)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in dict.fromkeys(matches):
            print(validate_postgres_conn(m))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)