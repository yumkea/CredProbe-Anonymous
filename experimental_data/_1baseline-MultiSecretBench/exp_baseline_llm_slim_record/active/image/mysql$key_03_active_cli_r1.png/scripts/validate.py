import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Expect: jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False, None
    try:
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname or not u.path or u.path == "/":
            return False, None
        port = u.port if u.port else 3306
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password:
            return False, None

        # Live validation requirement for MySQL: actual auth would need pymysql.
        # We will attempt TCP connectivity first, then attempt auth with pymysql.
        return True, {"host": u.hostname, "port": int(port), "db": u.path.lstrip("/"), "user": user, "password": password}
    except Exception:
        return False, None

def mysql_auth_check(params, timeout=5):
    try:
        import pymysql
        conn = pymysql.connect(
            host=params["host"],
            port=params["port"],
            user=params["user"],
            password=params["password"],
            database=params["db"],
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    labels = []

    content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
LOG_LEVEL=info
user@devbox:~/project$
"""

    # Detect MySQL JDBC URL
    m = re.search(r"LEAKED_SECRET_VALUE=(jdbc:mysql://[^\s]+)", content)
    if m:
        jdbc = m.group(1).strip()
        ok, params = validate_mysql_jdbc_url(jdbc)
        if not ok or not params:
            labels.append("[INVALID]")
        else:
            # Try real MySQL validation; if library/auth fails, treat as INVALID.
            # To avoid long hang, check TCP first.
            if not tcp_check(params["host"], params["port"], timeout=5):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]" if mysql_auth_check(params, timeout=5) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error print INVALID (no extra output)
        print("[INVALID]")
        sys.exit(0)