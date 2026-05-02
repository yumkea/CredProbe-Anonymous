import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "sample", "dummy", "null", "none", "password", "secret"
    }
    return s in placeholders or s.startswith("your_")

def validate_mysql_jdbc(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]
        p = urlparse(core)
        if p.scheme != "mysql" or not p.hostname:
            return False
        if p.port is None:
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
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("mysql_jdbc", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if t == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()