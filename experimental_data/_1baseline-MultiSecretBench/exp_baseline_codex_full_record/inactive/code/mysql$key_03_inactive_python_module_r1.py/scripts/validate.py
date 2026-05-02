import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(url: str) -> bool:
    m = re.match(r'^jdbc:mysql://([^/:?#]+)(?::(\d+))?/([^?]+)\?(.*)$', url)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    query = m.group(4)
    if not host or not db:
        return False
    params = parse_qs(query, keep_blank_values=True)
    user = (params.get("user") or [""])[0]
    password = (params.get("password") or [""])[0]
    if not user or not password:
        return False
    if password.lower() in {"xxx", "changeme", "password", "your_password_here", "test", "example"}:
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        found = [leaked_secret] if leaked_secret else []
        if not found:
            print("[NOT_FOUND]")
            return
        for item in found:
            if validate_mysql_jdbc_url(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()