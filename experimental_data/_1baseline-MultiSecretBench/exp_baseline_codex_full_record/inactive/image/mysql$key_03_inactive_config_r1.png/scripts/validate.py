import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    m = re.match(r'^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2)) if m.group(2) else 3306
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not host or not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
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
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        jdbc_match = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if jdbc_match:
            findings.append(("mysql_jdbc", jdbc_match.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()