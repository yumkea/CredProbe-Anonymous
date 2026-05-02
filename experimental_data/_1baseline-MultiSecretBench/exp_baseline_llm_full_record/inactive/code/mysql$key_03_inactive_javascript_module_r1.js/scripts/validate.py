import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Expect: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False

    url = jdbc_url[len("jdbc:"):]
    try:
        u = urlparse(url)
        if u.scheme != "mysql":
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else 3306
        if not u.path or u.path == "/":
            return False
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return False

        # Live validation allowed: do TCP reachability check to MySQL port (no auth attempt required by spec for MySQL)
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    # Detect MySQL connection string in provided content (hardcoded single extracted value)
    if leaked_secret and re.search(r'jdbc:mysql://', leaked_secret, re.IGNORECASE):
        found_any = True
        try:
            outputs.append("[VALID]" if validate_mysql_jdbc_url(leaked_secret) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unexpected runtime issues
        print("[INVALID]")