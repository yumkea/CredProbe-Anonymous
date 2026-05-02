import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or "3306")
    query = m.group(4)
    params = parse_qs(query)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not host or not user or not password:
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        found_any = False

        if leaked_secret:
            found_any = True
            if validate_mysql_jdbc_url(leaked_secret):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()