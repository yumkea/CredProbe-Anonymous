import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "xxxxx", "your_key_here", "your_api_key_here",
        "changeme", "todo", "<placeholder>", "placeholder", "example", "test"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url, timeout=5):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [None])[0]
        password = (qs.get("password") or [None])[0]
        if not host or not user or password is None:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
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
        findings = []

        m = re.search(r'LEAKED_SECRET="([^"]+)"', content)
        if m:
            leaked = m.group(1)
            if leaked.startswith("jdbc:mysql://"):
                findings.append(("mysql_jdbc", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(value, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()