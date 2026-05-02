import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return False

        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [None])[0]
        password = (qs.get("password") or [None])[0]

        if not host or not db or not user or password is None:
            return False

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            secret = m.group(1).strip()
            if validate_mysql_jdbc_url(secret):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")