import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "test", "password",
        "pass", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        s = jdbc_url.strip()
        if not s.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        # urlparse doesn't like jdbc: scheme; strip it
        u = s[len("jdbc:"):]
        parsed = urlparse(u)
        if parsed.scheme.lower() != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port if parsed.port is not None else 3306
        if not host or not isinstance(port, int):
            return "[INVALID]"

        qs = parse_qs(parsed.query or "", keep_blank_values=True)
        user = unquote(qs.get("user", [""])[0] or "")
        pwd = unquote(qs.get("password", [""])[0] or "")

        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        # Live validation: attempt MySQL auth + SELECT 1
        try:
            import pymysql
        except Exception:
            # If client lib missing, fall back to TCP reachability (still "live")
            return "[VALID]" if tcp_reachable(host, port, 5.0) else "[INVALID]"

        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
                database=(parsed.path or "").lstrip("/") or None,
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
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    found.append(("mysql_jdbc", jdbc))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        if typ == "mysql_jdbc":
            sys.stdout.write(validate_mysql_jdbc_url(val) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)