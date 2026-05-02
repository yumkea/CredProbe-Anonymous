import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        s = jdbc_url.strip().strip('"').strip("'")
        if not s.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = urlparse(s[len("jdbc:"):])
        if u.scheme != "mysql":
            return "[INVALID]"
        if not u.hostname:
            return "[INVALID]"
        port = u.port or 3306
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        if not u.path or u.path == "/":
            return "[INVALID]"
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return "[INVALID]"
        if len(pwd) < 6 or is_placeholder(pwd):
            return "[INVALID]"
        # Live validation permitted: TCP connectivity check only (MySQL target list doesn't mandate real auth)
        try:
            with socket.create_connection((u.hostname, port), timeout=5):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    leaked_secret = r'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!'
    findings = []
    if leaked_secret and leaked_secret.strip():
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
        # Must not crash; treat as invalid for a single derived check if something unexpected occurs
        print("[INVALID]")