import re
from urllib.parse import urlparse, parse_qs
import socket

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_mysql_jdbc_url(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]  # mysql://...
        p = urlparse(core)
        if p.scheme != "mysql":
            return False
        host = p.hostname
        port = p.port or 3306
        qs = parse_qs(p.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not host or not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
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

def main():
    results = []
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET="([^"]+)"', content)
        if m:
            leaked = m.group(1)
            if validate_mysql_jdbc_url(leaked):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()