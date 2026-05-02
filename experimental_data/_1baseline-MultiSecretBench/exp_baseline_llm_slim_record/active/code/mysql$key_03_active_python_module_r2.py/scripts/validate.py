import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "placeholder",
    ]
    return any(p in v for p in placeholders)

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        p = urlparse(url)

        if p.scheme != "mysql" or not p.hostname or not p.port:
            return "[INVALID]"

        qs = parse_qs(p.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "")

        if not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password) or len(password) < 8:
            return "[INVALID]"

        # Live validation: reachability check to MySQL port (per instructions for non-supported JDBC validation)
        if tcp_check(p.hostname, int(p.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    # Detect & validate
    if "jdbc:mysql://" in leaked_secret:
        results.append(validate_mysql_jdbc_url(leaked_secret))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                r = "[INVALID]"
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)