import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=p.port,
                user=p.username,
                password=p.password,
                dbname=p.path.lstrip("/"),
                connect_timeout=5,
                sslmode="prefer"
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"?(postgres(?:ql)?://[^"\s]+)"?', content, re.IGNORECASE)
        if m:
            found.append(("postgres", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "postgres":
                print("[VALID]" if validate_postgres_conn(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()