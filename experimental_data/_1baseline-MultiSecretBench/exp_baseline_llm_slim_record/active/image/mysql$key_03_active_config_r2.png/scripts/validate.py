import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False

    url = jdbc_url[len("jdbc:"):]
    parsed = urlparse(url)
    if parsed.scheme != "mysql":
        return False
    if not parsed.hostname:
        return False

    port = parsed.port if parsed.port else 3306
    if not (1 <= int(port) <= 65535):
        return False

    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()

    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    if len(pwd) < 8:
        return False

    try:
        s = socket.create_connection((parsed.hostname, int(port)), timeout=5)
        try:
            s.settimeout(5)
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    if isinstance(leaked_secret, str) and leaked_secret.strip():
        if leaked_secret.strip().startswith("jdbc:mysql://"):
            findings.append(("mysql_jdbc_url", leaked_secret.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")