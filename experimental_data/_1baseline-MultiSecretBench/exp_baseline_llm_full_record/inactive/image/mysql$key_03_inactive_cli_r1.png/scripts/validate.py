import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy",
        "replace_me", "replace-me", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Expected: jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]  # mysql://...
    try:
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        db = parsed.path.lstrip("/") if parsed.path else ""
        qs = parse_qs(parsed.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)

        if not host or not db or not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        if len(password) < 8:
            return False

        # Live validation: connect and run SELECT 1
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
                charset="utf8mb4",
                autocommit=True,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return row is not None
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found_any = False

    # Hardcoded extracted value(s) from provided file content
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    # Detect and validate MySQL JDBC URL
    if mysql_jdbc and mysql_jdbc.startswith("jdbc:mysql://"):
        found_any = True
        try:
            ok = validate_mysql_jdbc_url(mysql_jdbc)
            safe_print("[VALID]" if ok else "[INVALID]")
        except Exception:
            safe_print("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and must not print [ERROR]
        safe_print("[INVALID]")
        sys.exit(0)