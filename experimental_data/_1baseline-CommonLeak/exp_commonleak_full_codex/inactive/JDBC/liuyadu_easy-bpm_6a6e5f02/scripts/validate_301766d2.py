import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        qs = parse_qs(m.group(4), keep_blank_values=True)
        user = (qs.get("user") or [""])[0]
        pwd = (qs.get("password") or [""])[0]
        if not user or not pwd:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if value is None:
            return False
        v = value.strip()
        if len(v) < 1:
            return False
        placeholders = {
            "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
            "example", "test", "password", "12345678"
        }
        if v.lower() in placeholders:
            return False
        return len(v) >= 8
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        db_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        user = "root"
        password = "123456"

        results.append("[VALID]" if validate_mysql_jdbc(db_url) else "[INVALID]")
        results.append("[INVALID]" if not validate_generic_secret(user) else "[VALID]")
        results.append("[INVALID]" if not validate_generic_secret(password) else "[VALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")