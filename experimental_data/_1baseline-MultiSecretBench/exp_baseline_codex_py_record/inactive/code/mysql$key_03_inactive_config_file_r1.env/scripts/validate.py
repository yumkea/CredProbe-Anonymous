import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()

        if not host or not db or not user or not password:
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
                _ = cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        matches = re.findall(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if not matches:
            print("[NOT_FOUND]")
            return

        found_any = False
        for secret in matches:
            found_any = True
            if validate_mysql_jdbc_url(secret):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()