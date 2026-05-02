import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "passwd", "pwd", "null", "none", ""
    }
    if s in placeholders:
        return True
    if "your_" in s or "example" in s or "placeholder" in s:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql" or not p.hostname or not p.port:
        return False
    qs = parse_qs(p.query)
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    try:
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 1

if __name__ == "__main__":
    findings = []

    db_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    user = "root"
    password = "123456"

    findings.append(validate_mysql_jdbc_url(db_url))
    findings.append(validate_generic_secret(user))
    findings.append(validate_generic_secret(password))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")