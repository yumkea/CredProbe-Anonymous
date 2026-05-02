import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "password", "api_key"
    }
    return s in placeholders or s == ""

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(raw)
        if p.scheme != "mysql":
            return False
        if not p.hostname:
            return False
        if p.port is None:
            return False
        if not p.path or p.path == "/":
            return False
        qs = parse_qs(p.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
LOG_LEVEL=info
user@devbox:~/project$"""
        found = []

        m = re.search(r"LEAKED_SECRET_VALUE=(jdbc:mysql://[^\s]+)", content)
        if m:
            found.append(("mysql_jdbc", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()