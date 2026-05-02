import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "yourpassword", "your_password", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "default"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    if not host or port <= 0 or port > 65535:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url: str, username: str, password: str) -> str:
    try:
        if not url or not url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        if is_placeholder(username) or is_placeholder(password):
            return "[INVALID]"

        u = url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or None

        qs = parse_qs(parsed.query or "")
        if not username:
            username = (qs.get("user") or qs.get("username") or [None])[0]
        if not password:
            password = (qs.get("password") or [None])[0]

        if not host or not username or not password:
            return "[INVALID]"

        try:
            import pymysql
        except Exception:
            return "[INVALID]"

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=username,
                password=password,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        if is_placeholder(value):
            return "[INVALID]"
        v = value.strip().strip('"').strip("'")
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []

    # Extracted from provided file content
    jdbc_url = "jdbc:mysql://47.93.242.215:3306/story?useUnicode=true&characterEncoding=utf8"
    jdbc_username = "root"
    jdbc_password = "xmc117014"

    # Live validation: attempt MySQL connection and SELECT 1
    outputs.append(validate_mysql_jdbc(jdbc_url, jdbc_username, jdbc_password))

    # Also validate password as a generic secret (non-placeholder, length>=8)
    outputs.append(validate_generic_secret(jdbc_password))

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding
        print("[INVALID]")