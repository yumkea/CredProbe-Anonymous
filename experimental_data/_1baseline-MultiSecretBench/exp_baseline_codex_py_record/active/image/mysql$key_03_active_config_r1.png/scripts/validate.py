import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "placeholder", "example", "test", "null", "none"
    }
    return low in placeholders or low.startswith("your_") or low == ""

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]
    p = urlparse(raw)
    if p.scheme != "mysql" or not p.hostname:
        return False
    port = p.port or 3306
    qs = parse_qs(p.query)
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5)
    try:
        s.connect((p.hostname, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found = []
        m = re.search(r'LEAKED_SECRET="([^"]+)"', content)
        if m:
            found.append(m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for v in found:
            ok = validate_mysql_jdbc_url(v)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()