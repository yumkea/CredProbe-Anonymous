import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        query = parse_qs(parsed.query or "")
        user = (query.get("user") or [""])[0]
        password = (query.get("password") or [""])[0]
        if not host or not user or not password:
            return False
        if user.lower() in {"test", "example", "your_user", "changeme"}:
            return False
        if password.lower() in {"password", "test", "example", "your_password", "changeme"}:
            return False
        s = socket.create_connection((host, port), timeout=5)
        try:
            return True
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET="([^"]+)"', content)
        if m:
            secret = m.group(1)
            if validate_mysql_jdbc_url(secret):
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