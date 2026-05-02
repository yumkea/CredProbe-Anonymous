import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Expected: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql":
            return False
        if not u.hostname:
            return False
        port = int(u.port) if u.port else 3306
        if not (1 <= port <= 65535):
            return False
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""]) or [""])[0]
        pwd = (qs.get("password", [""]) or [""])[0]
        if not user or not pwd:
            return False

        # Live validation: TCP reachability to MySQL port
        return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def main() -> None:
    found_any = False

    # Extracted from provided file content (hardcoded)
    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    # Detect and validate only once (avoid duplicates in repeated snippets)
    if leaked_secret:
        found_any = True
        try:
            ok = validate_mysql_jdbc_url(leaked_secret)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected exception, avoid non-zero exit.
        # If nothing printed yet, print INVALID conservatively.
        print("[INVALID]")