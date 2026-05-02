import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "null", "none", ""
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_mysql_jdbc_url(url: str, timeout: float = 5.0) -> bool:
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    qs = parse_qs(m.group(4), keep_blank_values=True)
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    v = (value or "").strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        jdbc_password = "TestPass123!"
        jdbc_username = "testuser"

        found = False

        if jdbc_url:
            found = True
            results.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")

        if jdbc_password:
            found = True
            results.append("[VALID]" if validate_generic_secret(jdbc_password) else "[INVALID]")

        if jdbc_username:
            found = True
            results.append("[VALID]" if validate_generic_secret(jdbc_username) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")