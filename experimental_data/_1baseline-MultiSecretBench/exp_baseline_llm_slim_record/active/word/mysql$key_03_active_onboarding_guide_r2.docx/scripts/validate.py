import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    placeholders = {
        "changeme", "change_me", "your_password", "your_pass", "your_key", "your_api_key",
        "your_api_key_here", "your_token", "your_token_here", "todo", "tbd", "xxx",
        "<placeholder>", "placeholder", "example", "test", "password", "pass", "secret", "token", "key"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]  # mysql://...
    u = urlparse(raw)
    if u.scheme != "mysql":
        return False
    host = u.hostname
    port = u.port or 3306
    path_db = (u.path or "").lstrip("/")
    if not host or not path_db:
        return False

    qs = parse_qs(u.query or "", keep_blank_values=True)
    user = unquote(qs.get("user", [""])[0])
    password = unquote(qs.get("password", [""])[0])

    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False

    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    if mysql_jdbc:
        findings.append(("mysql_jdbc_url", mysql_jdbc))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()