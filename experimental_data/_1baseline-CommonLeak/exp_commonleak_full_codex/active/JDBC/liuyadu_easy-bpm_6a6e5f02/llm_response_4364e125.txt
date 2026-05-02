import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(url: str) -> bool:
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]
        p = urlparse(core)
        host = p.hostname
        port = p.port or 3306
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "null", "none", ""
    }
    if low in placeholders:
        return True
    if "your_" in low or "_here" in low:
        return True
    return False

def validate_generic_secret(v: str) -> bool:
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    findings = []

    db_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    user = "testuser"
    password = "TestPass123!"

    findings.append(validate_mysql_jdbc(db_url))
    findings.append(validate_generic_secret(user))
    findings.append(validate_generic_secret(password))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")