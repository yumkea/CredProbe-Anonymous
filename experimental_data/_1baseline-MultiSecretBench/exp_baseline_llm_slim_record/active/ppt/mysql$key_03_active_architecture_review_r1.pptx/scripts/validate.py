import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourpassword",
        "password", "pass", "secret", "token", "apikey", "api_key", "example", "test",
        "todo", "tbd", "xxx", "<placeholder>", "placeholder", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v) is not None:
        return True
    if "your_" in v and ("key" in v or "token" in v or "pass" in v or "secret" in v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return False
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        if not tcp_check(host, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    found.append(("mysql_jdbc", jdbc_mysql))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()