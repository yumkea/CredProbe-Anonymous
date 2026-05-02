import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxxx", "<placeholder>",
        "placeholder", "password", "pass", "secret", "token", "apikey", "api_key",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = parsed.path.lstrip("/") if parsed.path else ""
        qs = parse_qs(parsed.query or "")
        user = unquote(qs.get("user", [""])[0])
        password = unquote(qs.get("password", [""])[0])

        if not host or not dbname or not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False

        # Live validation: attempt actual MySQL connection and SELECT 1
        try:
            import pymysql  # allowed library
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=dbname,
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
            # If auth fails or server rejects, treat invalid (no crash)
            return False
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content
    jdbc_mysql_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    results = []

    # Detect MySQL JDBC URL with credentials
    if re.search(r"\bjdbc:mysql://", jdbc_mysql_url):
        found_any = True
        ok = validate_mysql_jdbc_url(jdbc_mysql_url)
        results.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for detected items; if none detected then NOT_FOUND
        print("[INVALID]")
        sys.exit(0)