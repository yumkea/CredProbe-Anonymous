import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "api_key", "apikey", "token", "secret", "none", "null"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_generic_secret(v):
    if not v or is_placeholder(v):
        return False
    return len(v) >= 8

def validate_mysql_jdbc_url(url):
    try:
        m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", url)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        qs = parse_qs(m.group(4), keep_blank_values=True)
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not host or not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        mysql_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        mysql_username = "scarecrow"
        mysql_password = "@3$#@^`)8jL_%~4#*B}#!~"

        found_any = False

        if mysql_url:
            found_any = True
            results.append("[VALID]" if validate_mysql_jdbc_url(mysql_url) else "[INVALID]")

        for v in (mysql_username, mysql_password):
            if v:
                found_any = True
                results.append("[VALID]" if validate_generic_secret(v) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()