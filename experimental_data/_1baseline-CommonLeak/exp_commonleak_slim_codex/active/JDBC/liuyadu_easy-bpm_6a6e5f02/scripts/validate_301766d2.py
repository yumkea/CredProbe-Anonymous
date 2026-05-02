import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(url):
    try:
        m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", url)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4)
        params = parse_qs(query)
        user = params.get("user", [""])[0]
        password = params.get("password", [""])[0]
        if not user or not password:
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def is_placeholder(v):
    low = v.strip().lower()
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "your_api_key_here"}
    return low in placeholders or low.startswith("your_")

def validate_generic_secret(v):
    if not v or is_placeholder(v):
        return False
    return len(v) >= 8

if __name__ == "__main__":
    results = []
    try:
        db_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        user = "testuser"
        password = "TestPass123!"

        results.append("[VALID]" if validate_mysql_jdbc(db_url) else "[INVALID]")
        results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")