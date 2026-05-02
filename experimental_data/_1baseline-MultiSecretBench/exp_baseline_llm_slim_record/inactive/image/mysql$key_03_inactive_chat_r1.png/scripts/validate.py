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
    if v in {"", "null", "none", "nil"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here",
        "yourpassword", "your_password", "password", "pass", "secret",
        "todo", "tbd", "example", "sample", "test", "xxx", "redacted",
        "<placeholder>", "[placeholder]"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    rest = jdbc_url[len("jdbc:"):]
    u = urlparse(rest)
    if u.scheme != "mysql":
        return False
    if not u.hostname or not u.port:
        return False
    if not u.path or u.path == "/":
        return False
    qs = parse_qs(u.query)
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    return True

def main():
    outputs = []

    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    if validate_mysql_jdbc_url(jdbc):
        host = "219.223.206.186"
        port = 3307
        ok = tcp_check(host, port, timeout=5)
        outputs.append("[VALID]" if ok else "[INVALID]")
    else:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")