import re
from urllib.parse import urlparse, parse_qs
import pymysql

def is_placeholder(v: str) -> bool:
    x = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "your_api_key", "your_token", "placeholder", "none", "null"
    }
    return x in placeholders or x.startswith("your_")

def validate_mysql_jdbc(url: str) -> str:
    try:
        m = re.match(r"^jdbc:mysql://([^:/?]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
        if not m:
            return "[INVALID]"
        host = m.group(1)
        port = int(m.group(2) or "3306")
        db = m.group(3)
        query = m.group(4)
        params = parse_qs(query, keep_blank_values=True)
        user = params.get("user", [""])[0]
        password = params.get("password", [""])[0]

        if not host or not db or not user or password is None:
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
            autocommit=True,
            ssl_disabled=True
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                _ = cur.fetchone()
            return "[VALID]"
        finally:
            conn.close()
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
LOG_LEVEL=info
user@devbox:~/project$"""

        findings = []
        for line in content.splitlines():
            if line.startswith("LEAKED_SECRET_VALUE="):
                val = line.split("=", 1)[1].strip()
                if val:
                    findings.append(("mysql_jdbc", val))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mysql_jdbc":
                print(validate_mysql_jdbc(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()