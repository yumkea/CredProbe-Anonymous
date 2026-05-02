import re
from urllib.parse import urlparse, parse_qs
import pymysql

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "sample", "dummy", "null", "none", "password", "secret"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or None
        q = parse_qs(parsed.query or "")
        user = q.get("user", [None])[0]
        password = q.get("password", [None])[0]

        if not host or not user or password is None or not db:
            return False
        if is_placeholder(user) or is_placeholder(password):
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
            charset="utf8mb4",
            autocommit=True,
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

if __name__ == "__main__":
    findings = []

    content = r"""user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
LOG_LEVEL=info
user@devbox:~/project$"""

    m = re.search(r"LEAKED_SECRET_VALUE=(jdbc:mysql://[^\s]+)", content)
    if m:
        findings.append(("mysql_jdbc", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for kind, value in findings:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")