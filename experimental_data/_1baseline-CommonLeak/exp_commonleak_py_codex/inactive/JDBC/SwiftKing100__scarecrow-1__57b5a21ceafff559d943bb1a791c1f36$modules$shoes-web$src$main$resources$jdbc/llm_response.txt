import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "password", "secret", "token"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    qs = parse_qs(m.group(4), keep_blank_values=True)
    user = qs.get("user", [""])[0]
    pwd = qs.get("password", [""])[0]
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    return tcp_check(host, port, 5.0)

def validate_generic_secret(v: str) -> bool:
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        jdbc_username = "scarecrow"
        jdbc_password = "@3$#@^`)8jL_%~4#*B}#!~"

        # Detected: MySQL JDBC connection string with embedded credentials
        results.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")

        # Detected: generic secret-like password field
        results.append("[VALID]" if validate_generic_secret(jdbc_password) else "[INVALID]")

        # username is not treated as PII/secret per strict under-reporting preference

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Per requirement: do not crash, always exit 0
        print("[INVALID]")