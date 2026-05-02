import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url: str, timeout: float = 5.0) -> bool:
    m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2)) if m.group(2) else 3306
    query = m.group(4)
    params = parse_qs(query)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not user or not password:
        return False
    if user.lower() in {"test", "example", "your_user", "username"}:
        return False
    if password.lower() in {"changeme", "password", "example", "your_password"}:
        return False
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = [
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        ]
        if not findings:
            print("[NOT_FOUND]")
            return
        for item in findings:
            ok = validate_mysql_jdbc(item)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()