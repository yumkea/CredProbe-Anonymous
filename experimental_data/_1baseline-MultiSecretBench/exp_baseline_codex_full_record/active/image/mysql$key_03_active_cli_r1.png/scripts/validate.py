import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "password", "secret"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc_url(url: str) -> bool:
    if not url.startswith("jdbc:mysql://"):
        return False
    core = url[len("jdbc:"):]
    p = urlparse(core)
    if p.scheme != "mysql" or not p.hostname:
        return False
    if p.port is None or p.port <= 0:
        return False
    qs = parse_qs(p.query)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    return True

def main():
    try:
        text = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
LOG_LEVEL=info
user@devbox:~/project$"""
        findings = re.findall(r"LEAKED_SECRET_VALUE=(jdbc:mysql://[^\s]+)", text)
        if not findings:
            print("[NOT_FOUND]")
            return
        for item in findings:
            if validate_mysql_jdbc_url(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()