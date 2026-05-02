import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    # jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        u = urlparse(jdbc_url[len("jdbc:"):])  # parse as mysql://...
        if u.scheme != "mysql":
            return False
        if not u.hostname:
            return False
        port = u.port or 3306
        if not (1 <= int(port) <= 65535):
            return False
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return False

        # Live validation per constraints: do TCP reachability check for MySQL port
        return tcp_connect(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        findings = []

        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings.append(("mysql_jdbc", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; output INVALID on any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()