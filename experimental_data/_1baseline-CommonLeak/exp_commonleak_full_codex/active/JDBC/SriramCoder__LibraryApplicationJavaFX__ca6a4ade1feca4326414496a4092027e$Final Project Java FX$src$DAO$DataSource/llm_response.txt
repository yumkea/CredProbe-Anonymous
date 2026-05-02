import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "passwd", "secret", "token", "apikey"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(jdbc_url: str):
    try:
        m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", jdbc_url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or "3306")
        query = m.group(4) or ""
        qs = parse_qs(query)
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not host or not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(pwd) < 8:
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value: str):
    try:
        if not value or not value.strip():
            return False
        if is_placeholder(value):
            return False
        return len(value.strip()) >= 8
    except Exception:
        return False

if __name__ == "__main__":
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    username = "testuser"
    password = "TestPass123!"

    findings.append(validate_mysql_jdbc(jdbc_url))
    findings.append(validate_generic_secret(password))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")