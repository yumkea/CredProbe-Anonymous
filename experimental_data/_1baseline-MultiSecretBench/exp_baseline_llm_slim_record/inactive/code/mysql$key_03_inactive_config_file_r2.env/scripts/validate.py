import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "yourtoken", "your_token", "todo", "tbd",
        "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "null", "none"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Parse: jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]  # mysql://...
    parsed = urlparse(u)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    dbname = (parsed.path or "").lstrip("/")
    if not host or not dbname:
        return False
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False

    # Live validation: try real MySQL connection (read-only SELECT 1)
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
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
        # If library/network/auth errors, mark invalid (do not crash)
        return False

def main():
    try:
        found_any = False
        outputs = []

        leaked = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        if leaked and leaked.strip():
            found_any = True
            ok = validate_mysql_jdbc_url(leaked.strip().strip('"').strip("'"))
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                sys.stdout.write(line + "\n")
    except Exception:
        # Must not crash; print INVALID for safety and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()