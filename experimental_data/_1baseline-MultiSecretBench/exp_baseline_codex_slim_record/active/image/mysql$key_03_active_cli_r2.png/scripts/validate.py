import re
from urllib.parse import urlparse, parse_qs
import pymysql

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "password", "secret"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        raw = jdbc_url[len("jdbc:"):]
        parsed = urlparse(raw)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return "[INVALID]"

        host = parsed.hostname
        port = parsed.port or 3306
        db = parsed.path.lstrip("/") if parsed.path else ""
        q = parse_qs(parsed.query)

        user = (q.get("user", [""])[0] or "").strip()
        password = (q.get("password", [""])[0] or "").strip()

        if not user or not password or not db:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                if row and int(row[0]) == 1:
                    return "[VALID]"
                return "[INVALID]"
        finally:
            conn.close()
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
LOG_LEVEL=info
user@devbox:~/project$"""
        matches = re.findall(r"LEAKED_SECRET_VALUE=(jdbc:mysql://[^\s]+)", text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            print(validate_mysql_jdbc(m))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()