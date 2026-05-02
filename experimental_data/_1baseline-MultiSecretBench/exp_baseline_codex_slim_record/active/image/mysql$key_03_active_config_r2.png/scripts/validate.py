import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "undefined"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]  # mysql://...
    u = urlparse(core)
    if u.scheme != "mysql" or not u.hostname:
        return False
    host = u.hostname
    port = u.port or 3306
    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    try:
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()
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
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            secret_val = m.group(1).strip()
            findings.append(("mysql_jdbc", secret_val))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()