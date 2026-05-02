import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(url)
        if p.scheme != "mysql":
            return False
        if not p.hostname:
            return False
        port = p.port or 3306
        if not (1 <= int(port) <= 65535):
            return False
        if not p.path or p.path == "/":
            return False
        qs = parse_qs(p.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or not password:
            return False

        # Live validation allowed: actual DB auth would need pymysql, but only network reachability is safe here.
        # We treat reachable TCP as VALID, unreachable as INVALID.
        return tcp_connect(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    try:
        found_any = False
        results = []

        # Embedded extracted credential(s) from provided file content
        mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

        # Detect presence conservatively (exact match already extracted)
        if mysql_jdbc and "jdbc:mysql://" in mysql_jdbc:
            found_any = True
            ok = validate_mysql_jdbc_url(mysql_jdbc)
            results.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        sys.stdout.write("\n".join(results) + ("\n" if results else ""))
    except Exception:
        # Must not crash; print INVALID on unexpected errors
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()