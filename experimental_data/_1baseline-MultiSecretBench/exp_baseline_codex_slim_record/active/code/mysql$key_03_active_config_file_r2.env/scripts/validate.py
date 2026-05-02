import re
from urllib.parse import urlparse, parse_qs
import socket

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]
    parsed = urlparse(raw)
    if parsed.scheme != "mysql" or not parsed.hostname:
        return False

    port = parsed.port or 3306
    qs = parse_qs(parsed.query)
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()

    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    try:
        with socket.create_connection((parsed.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if not m:
            print("[NOT_FOUND]")
            return

        secret = m.group(1).strip()
        if not secret:
            print("[NOT_FOUND]")
            return

        if validate_mysql_jdbc_url(secret):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()