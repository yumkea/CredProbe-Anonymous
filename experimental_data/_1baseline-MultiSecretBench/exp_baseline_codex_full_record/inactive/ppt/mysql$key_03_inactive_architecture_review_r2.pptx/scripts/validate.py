import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url):
    m = re.match(r'^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not user or not password:
        return False
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password", "12345678"}
    if password.strip().lower() in placeholders:
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("mysql_jdbc", "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!")
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "mysql_jdbc":
                    print("[VALID]" if validate_mysql_jdbc_url(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")