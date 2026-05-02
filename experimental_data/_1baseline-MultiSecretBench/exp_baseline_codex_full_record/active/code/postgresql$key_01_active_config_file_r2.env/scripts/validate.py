import re
from urllib.parse import urlparse
import psycopg2

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.path or len(p.path) <= 1:
            return False
        port = p.port or 5432
        dbname = p.path.lstrip("/")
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
        finally:
            conn.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        matches = re.findall(r'postgres(?:ql)?://[^\s"\']+', content)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for s in matches:
                print("[VALID]" if validate_postgres_conn(s) else "[INVALID]")
    except Exception:
        print("[INVALID]")