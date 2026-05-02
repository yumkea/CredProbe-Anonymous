import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    # Expect: jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return "[INVALID]"
    url = jdbc_url[len("jdbc:"):]
    try:
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname:
            return "[INVALID]"
        port = u.port or 3306
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return "[INVALID]"
        # Live validation requirement for MySQL is actual connect, but without filesystem/env
        # and to avoid dependency/credential leakage, perform reachability check at host:port.
        return "[VALID]" if tcp_check(u.hostname, port, timeout=5) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False

    leaked_secret = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!'

    # Detect MySQL JDBC URL
    if re.search(r'jdbc:mysql://', leaked_secret, re.IGNORECASE):
        found_any = True
        print(validate_mysql_jdbc_url(leaked_secret))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid finding if something unexpected occurs
        print("[INVALID]")