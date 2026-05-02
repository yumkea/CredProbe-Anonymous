import re
import sys
from urllib.parse import urlparse, parse_qs
import pymysql

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "password", "passwd", "secret", "token", "key"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, fallback_user: str = None, fallback_pass: str = None) -> bool:
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]
    p = urlparse(u)
    host = p.hostname
    port = p.port or 3306
    db = (p.path or "").lstrip("/") or None
    qs = parse_qs(p.query or "")
    user = (qs.get("user", [None])[0] or fallback_user)
    pw = (qs.get("password", [None])[0] or fallback_pass)
    if not host or not user or pw is None or is_placeholder(user) or is_placeholder(pw):
        return False
    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pw,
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
                return row is not None and row[0] == 1
        finally:
            conn.close()
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if not isinstance(value, str):
        return False
    v = value.strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def main():
    found = 0

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    jdbc_username = "testuser"
    jdbc_password = "TestPass123!"

    # Validate JDBC MySQL connection string (live)
    found += 1
    try:
        ok = validate_mysql_jdbc_url(jdbc_url, fallback_user=jdbc_username, fallback_pass=jdbc_password)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

    # Validate explicit password field as generic secret (format/placeholder check)
    found += 1
    try:
        ok = validate_generic_secret(jdbc_password)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)