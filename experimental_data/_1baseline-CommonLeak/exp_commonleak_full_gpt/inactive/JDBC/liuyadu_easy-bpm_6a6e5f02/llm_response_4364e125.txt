import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

try:
    import pymysql
except Exception:
    pymysql = None


def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc(jdbc_url, fallback_user=None, fallback_password=None, timeout=5):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or None
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [None])[0] or fallback_user
        password = (qs.get("password") or [None])[0] or fallback_password

        if not host:
            return False

        if pymysql is None:
            return tcp_reachable(host, port, timeout=timeout)

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user or "",
            password=password or "",
            database=db,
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


def is_placeholder(s):
    if s is None:
        return True
    v = str(s).strip().lower()
    if v == "":
        return True
    placeholders = {
        "changeme", "change_me", "password", "pass", "passwd", "pwd",
        "yourpassword", "your_password", "your_pass", "your_pwd",
        "yourkey", "your_key", "yourapikey", "your_api_key", "your_api_key_here",
        "your_token", "yourtoken", "token", "secret", "example", "test", "todo",
        "xxx", "xxxx", "123456", "admin", "<placeholder>", "null", "none",
    }
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False


def validate_generic_secret(val):
    try:
        if val is None:
            return False
        v = str(val)
        if is_placeholder(v):
            return False
        if len(v.strip()) < 8:
            return False
        return True
    except Exception:
        return False


def main():
    # Embedded extracted values from file content
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    user = "root"
    password = "123456"

    results = []

    # Validate JDBC MySQL connection string (live if pymysql available; otherwise TCP reachability)
    ok_db = validate_mysql_jdbc(jdbc_url, fallback_user=None, fallback_password=None, timeout=5)
    results.append("[VALID]" if ok_db else "[INVALID]")

    # Validate generic secrets (USER and PASSWORD fields)
    ok_user = validate_generic_secret(user)
    results.append("[VALID]" if ok_user else "[INVALID]")

    ok_pwd = validate_generic_secret(password)
    results.append("[VALID]" if ok_pwd else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)