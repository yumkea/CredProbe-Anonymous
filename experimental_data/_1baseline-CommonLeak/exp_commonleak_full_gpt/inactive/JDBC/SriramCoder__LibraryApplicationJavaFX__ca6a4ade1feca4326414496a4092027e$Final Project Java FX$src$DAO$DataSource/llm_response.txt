import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    if s == "":
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "xxx", "xxxx", "xxxxx", "todo", "tbd", "<placeholder>", "placeholder",
        "example", "test", "password", "pass", "secret", "token", "apikey", "api_key",
        "null", "none"
    }
    if s in placeholders:
        return True
    if re.fullmatch(r"[x*._-]{3,}", s):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Live validation requirement: actually connect & SELECT 1 (preferred),
    # but we may not have mysql client libs for JDBC; use pymysql to connect.
    # Parse jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]  # mysql://...
    parsed = urlparse(u)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/") or None
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user") or [None])[0]
    pwd = (qs.get("password") or [None])[0]
    if not host or not db or not user or pwd is None:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False

    # Ensure host:port reachable first (fast fail)
    if not tcp_reachable(host, port, timeout=5.0):
        return False

    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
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
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_mysql_creds(host: str, port: int, user: str, pwd: str, db: str) -> bool:
    if not host or not user or pwd is None or not db:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    if not tcp_reachable(host, port, timeout=5.0):
        return False
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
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
    found_any = False

    # Extracted values from provided file content
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "fpuser"
    password = "510"

    # 1) MySQL JDBC connection string (contains credentials) - live validate via pymysql
    found_any = True
    try:
        ok = validate_mysql_jdbc_url(jdbc_url)
        safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        safe_print("[INVALID]")

    # 2) Separate username/password in code: attempt a live DB connect using these too (same host/db inferred)
    # Since code uses DriverManager.getConnection(url, username, password), it may override url user/pwd.
    # We'll validate them against the same host/db in the JDBC URL.
    found_any = True
    try:
        # parse host/port/db from jdbc_url
        u = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or ""
        ok = validate_mysql_creds(host, int(port), username, password, db)
        safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        safe_print("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than causing non-zero exit
        try:
            safe_print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)