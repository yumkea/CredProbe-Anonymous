import re
import socket
from urllib.parse import urlparse, parse_qs

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False

    parsed = urlparse(jdbc_url[len("jdbc:"):])
    if parsed.scheme != "mysql":
        return False
    if not parsed.hostname or not parsed.port or not parsed.path:
        return False

    qs = parse_qs(parsed.query, keep_blank_values=True)
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password:
        return False

    return tcp_check(parsed.hostname, int(parsed.port), timeout=5.0)

def main():
    try:
        found = []
        # Detect MySQL JDBC URL(s)
        if re.search(r'jdbc:mysql://', LEAKED_SECRET):
            found.append(("mysql_jdbc", LEAKED_SECRET))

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
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()