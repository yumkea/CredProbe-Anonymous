import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(url):
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    qs = parse_qs(m.group(4), keep_blank_values=True)
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not host or not db or not user or not password:
        return False
    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True,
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

if __name__ == "__main__":
    results = []
    try:
        content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
LOG_LEVEL=info
user@devbox:~/project$"""
        match = re.search(r"LEAKED_SECRET_VALUE=(jdbc:mysql://\\S+|jdbc:mysql://[^\\n\\r]+)", content)
        if match:
            jdbc_url = match.group(1)
            results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")