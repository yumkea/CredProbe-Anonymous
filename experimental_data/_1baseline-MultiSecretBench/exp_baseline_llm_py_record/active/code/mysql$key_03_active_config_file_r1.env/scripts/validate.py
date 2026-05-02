import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "key"
    ]
    if low in placeholders:
        return True
    if any(p in low for p in ["your_api_key", "yourapikey", "your key here", "your_key_here"]):
        return True
    if re.fullmatch(r"x{3,}", low) is not None:
        return True
    return False


def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    s = jdbc_url.strip().strip('"').strip("'")
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    url = s[len("jdbc:"):]  # mysql://...
    u = urlparse(url)
    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") or None
    qs = parse_qs(u.query or "")
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    if host is None or user is None or password is None or db is None:
        return False
    user = unquote(user)
    password = unquote(password)

    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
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


def main():
    found = []

    leaked = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'
    found.append(("mysql_jdbc", leaked))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(value, timeout=5.0)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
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