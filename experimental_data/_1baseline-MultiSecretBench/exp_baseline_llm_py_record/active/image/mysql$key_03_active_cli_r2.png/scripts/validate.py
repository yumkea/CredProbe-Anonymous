import re
import socket
from urllib.parse import urlparse, parse_qs

VALUE = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname:
            return False
        port = u.port or 3306
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""]) or [""])[0]
        password = (qs.get("password", [""]) or [""])[0]
        if not user or not password:
            return False
        if len(password) < 4:
            return False
        # Live validation: TCP reachability to MySQL port (as per constraints; no subprocess; pymysql not required for JDBC URL)
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    try:
        candidates = []

        # MySQL JDBC URL detection (specific)
        if "jdbc:mysql://" in VALUE:
            candidates.append(("mysql_jdbc", VALUE))

        # Generic secret detection (avoid over-reporting; only if obvious key-value in provided content)
        # Not adding extra candidates here since file already labels the leaked value explicitly.

        results = []
        for typ, val in candidates:
            found_any = True
            ok = False
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
            results.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return
        for r in results:
            print(r)
    except Exception:
        # Must not crash; print INVALID for the item if found else NOT_FOUND
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()