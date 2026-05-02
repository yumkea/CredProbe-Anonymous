import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not host or not user or not password:
            return False
        try:
            s = socket.create_connection((host, port), timeout=5)
            s.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        findings = []
        text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
        if m:
            findings.append(("mysql_jdbc", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()