import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if v in {"", "null", "none", "nil"}:
        return True
    placeholders = [
        "changeme", "change_me", "change-me", "your_key_here", "your-key-here", "yourapikey",
        "your_api_key", "your api key", "todo", "tbd", "xxx", "placeholder", "<placeholder>",
        "example", "sample", "test", "password", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    parsed = urlparse(url)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    if not host:
        return False

    qs = parse_qs(parsed.query or "", keep_blank_values=True)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user or "")
    password = unquote(password or "")

    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False

    # Live validation per constraints: attempt actual MySQL auth + SELECT 1
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=(parsed.path or "").lstrip("/") or None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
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
        # If auth fails, INVALID. If network down, still INVALID (cannot verify usable).
        return False

def main():
    found = []

    leaked = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!'
    if re.search(r'jdbc:mysql://', leaked, re.IGNORECASE):
        found.append(("mysql_jdbc", leaked))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for a conservative outcome.
        sys.stdout.write("[INVALID]\n")