import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "password", "pass", "test", "todo",
        "example", "placeholder", "<placeholder>", "xxx", "xxxx", "dummy", "sample",
        "insert_here", "replace_me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example", "dummy", "todo"]):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        # Convert JDBC URL to parseable URL
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "", keep_blank_values=True)
        user = unquote(qs.get("user", [""])[0])
        password = unquote(qs.get("password", [""])[0])

        # Basic sanity checks
        if not host or not re.match(r"^[A-Za-z0-9.\-]+$", host):
            return "[INVALID]"
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        if not user or is_placeholder(user):
            return "[INVALID]"
        if not password or is_placeholder(password):
            return "[INVALID]"
        if len(password) < 8:
            return "[INVALID]"

        # Live check: TCP connectivity to MySQL port (allowed method for DB category when no pymysql DSN)
        if tcp_check(host, port, timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Embedded extracted value(s) from provided file content
    jdbc_mysql_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    found = []

    # Detect and validate
    if "jdbc:mysql://" in jdbc_mysql_url:
        found.append(validate_mysql_jdbc_url(jdbc_mysql_url))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        for r in found:
            sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        # If nothing printed yet, print one INVALID line to ensure exit code 0 with output.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)