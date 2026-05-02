import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        m = re.match(r'^\s*jdbc:(mysql://.+)\s*$', jdbc_url, re.IGNORECASE)
        if not m:
            return "[INVALID]"
        url = m.group(1)
        u = urlparse(url)
        if u.scheme.lower() != "mysql":
            return "[INVALID]"
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        if not host or not db:
            return "[INVALID]"
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        if not tcp_check(host, port, timeout=5):
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    findings.append(("mysql_jdbc_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "mysql_jdbc_url":
            print(validate_mysql_jdbc_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")