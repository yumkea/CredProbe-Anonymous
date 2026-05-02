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
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        u = jdbc_url.strip().strip('"').strip("'")
        if not u.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = u[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()

        if not host or not db or not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        # Live validation (per spec): TCP reachability check for DB host:port
        return "[VALID]" if tcp_check(host, port, timeout=5) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        found = []

        content = r'''APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
'''
        m = re.search(r'LEAKED_SECRET\s*=\s*"(jdbc:mysql://[^"]+)"', content, re.IGNORECASE)
        if m:
            found.append(("mysql_jdbc", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mysql_jdbc":
                print(validate_mysql_jdbc_url(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()