import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql

FILE_TEXT = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

TIMEOUT = 5


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "placeholder", "<placeholder>",
        "example", "sample", "test", "xxx", "xxxxx", "redacted", "null", "none",
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_api_key", "your-key", "your key", "put_key_here", "replace_me"]):
        return True
    return False


def tcp_reachable(host: str, port: int, timeout: int = TIMEOUT) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    parsed = urlparse(url)
    host = parsed.hostname
    port = parsed.port or 3306
    db = parsed.path.lstrip("/") if parsed.path else ""
    qs = parse_qs(parsed.query or "")
    user = unquote(qs.get("user", [""])[0])
    password = unquote(qs.get("password", [""])[0])

    if not host or not db or not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=TIMEOUT,
            read_timeout=TIMEOUT,
            write_timeout=TIMEOUT,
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


def extract_secrets(text: str):
    found = []

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        val = m.group(1).strip()
        if val:
            found.append(("mysql_jdbc_url", val))

    return found


def main():
    try:
        items = extract_secrets(FILE_TEXT)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in items:
            ok = False
            try:
                if kind == "mysql_jdbc_url":
                    ok = validate_mysql_jdbc_url(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()