import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    if val is None:
        return True
    v = val.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "todo", "tbd", "example", "test", "placeholder",
        "<placeholder>", "replace_me", "replace-this", "dummy", "sample"
    ]
    if any(p in v for p in placeholders):
        return True
    if v in {"password", "pass", "secret", "token", "apikey", "api_key", "key"}:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        qs = parse_qs(u.query or "")
        user = qs.get("user", [None])[0]
        password = qs.get("password", [None])[0]
        if not host or not db or not user or password is None:
            return False
        user = unquote(user)
        password = unquote(password)

        if is_placeholder(user) or is_placeholder(password) or len(password) < 1:
            return False

        try:
            import pymysql
        except Exception:
            return False

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
                charset="utf8mb4",
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        except Exception:
            return False
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
LOG_LEVEL=info
user@devbox:~/project$
"""
        found = []

        m = re.search(r"LEAKED_SECRET_VALUE\s*=\s*(jdbc:mysql://[^\s]+)", text)
        if m:
            found.append(("mysql_jdbc", m.group(1).strip()))

        if not found:
            safe_print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()