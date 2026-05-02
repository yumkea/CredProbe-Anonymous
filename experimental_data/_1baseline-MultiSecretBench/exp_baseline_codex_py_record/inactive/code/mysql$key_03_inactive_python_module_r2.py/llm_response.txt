import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(url: str) -> bool:
    if not url.startswith("jdbc:mysql://"):
        return False
    core = url[len("jdbc:"):]
    p = urlparse(core)
    if p.scheme != "mysql" or not p.hostname:
        return False
    qs = parse_qs(p.query or "")
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password:
        return False
    placeholders = {"xxx", "changeme", "your_password", "your_user", "test", "example", "todo", "placeholder"}
    if user.strip().lower() in placeholders or password.strip().lower() in placeholders:
        return False
    host = p.hostname
    port = p.port or 3306
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings = []

        if re.search(r"jdbc:mysql://", leaked_secret, re.IGNORECASE):
            findings.append(("mysql_jdbc", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()