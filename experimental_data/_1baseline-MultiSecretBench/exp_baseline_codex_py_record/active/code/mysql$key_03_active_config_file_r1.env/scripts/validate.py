import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "dummy", "null", "none", "undefined", "your_api_key"
    }
    return s in placeholders or s.startswith("your_")

def validate_mysql_jdbc(url: str) -> bool:
    if not isinstance(url, str) or not url.startswith("jdbc:mysql://"):
        return False
    core = url[len("jdbc:"):]
    p = urlparse(core)
    if p.scheme != "mysql" or not p.hostname:
        return False
    if p.port is None or not (1 <= p.port <= 65535):
        return False
    qs = parse_qs(p.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    return True

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if not m:
            print("[NOT_FOUND]")
            return
        leaked = m.group(1).strip()
        if validate_mysql_jdbc(leaked):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()