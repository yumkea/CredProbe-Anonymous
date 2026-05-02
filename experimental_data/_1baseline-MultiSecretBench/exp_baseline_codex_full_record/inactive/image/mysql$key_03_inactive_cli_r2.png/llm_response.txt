import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    if s in placeholders:
        return True
    if "placeholder" in s or "your_" in s:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]
    p = urlparse(u)
    if p.scheme != "mysql" or not p.hostname:
        return False
    if p.port is None:
        return False
    qs = parse_qs(p.query)
    user = qs.get("user", [""])[0]
    pwd = qs.get("password", [""])[0]
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    return True

def main():
    try:
        content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
LOG_LEVEL=info
user@devbox:~/project$"""
        m = re.search(r"LEAKED_SECRET_VALUE=(jdbc:mysql://[^\s]+)", content)
        if not m:
            print("[NOT_FOUND]")
            return
        secret = m.group(1).strip()
        if validate_mysql_jdbc_url(secret):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()