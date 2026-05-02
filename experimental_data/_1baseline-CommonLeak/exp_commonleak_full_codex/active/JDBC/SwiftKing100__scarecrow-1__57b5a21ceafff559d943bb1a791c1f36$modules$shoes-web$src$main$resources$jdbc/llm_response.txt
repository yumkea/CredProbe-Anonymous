import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "null", "none"
    }
    if low in placeholders:
        return True
    if "your_" in low and ("key" in low or "token" in low or "password" in low):
        return True
    return False

def validate_mysql_jdbc_url(url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def main():
    results = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    username = "scarecrow"
    password = "@3$#@^`)8jL_%~4#*B}#!~"

    # Secret 1: MySQL JDBC URL with embedded credentials
    results.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")

    # Secret 2: Explicit DB password field (generic secret validation)
    results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")