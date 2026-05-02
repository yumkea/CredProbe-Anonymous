import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]  # mysql://...
    u = urlparse(url)
    if u.scheme != "mysql":
        return False
    if not u.hostname:
        return False
    port = u.port if u.port else 3306
    if not (1 <= int(port) <= 65535):
        return False
    if not u.path or u.path == "/":
        return False
    q = parse_qs(u.query or "")
    user = (q.get("user", [""])[0] or "").strip()
    password = (q.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    # "Live validation" per allowed methods: check TCP connectivity to host:port
    return tcp_check(u.hostname, int(port), timeout=5)

def main():
    found = []

    content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
LOG_LEVEL=info
user@devbox:~/project$
"""

    m = re.search(r"LEAKED_SECRET_VALUE=(jdbc:mysql://[^\s]+)", content)
    if m:
        found.append(("mysql_jdbc", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()