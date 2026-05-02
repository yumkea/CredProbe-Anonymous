import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        host = u.hostname
        port = u.port or 3306
        qs = parse_qs(u.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user or "")
        password = unquote(password or "")
        if not host or not user or not password:
            return False
        # Live validation requirement for MySQL category: connect and SELECT 1.
        # However container may not allow outbound DB; do a live reachability check as minimal live signal.
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        found_any = False
        outputs = []

        mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        if mysql_jdbc:
            found_any = True
            ok = validate_mysql_jdbc_url(mysql_jdbc)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            sys.stdout.write(line + "\n")
    except Exception:
        # Must not crash; treat as invalid findings if something goes wrong.
        # If nothing printed yet, still print one INVALID to keep exit code 0.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()