import re
import socket
from urllib.parse import urlparse, parse_qs

LEAKED = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.lower().startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]
    u = urlparse(raw)
    if u.scheme != "mysql":
        return False
    if not u.hostname:
        return False
    port = u.port or 3306
    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    password = (qs.get("password", [""]) or [""])[0]
    if not user or not password:
        return False
    if len(password) < 1:
        return False
    if not tcp_check(u.hostname, int(port), timeout=5.0):
        return False
    return True

def main():
    found_any = False
    try:
        candidates = []
        if LEAKED:
            candidates.append(LEAKED)

        for c in candidates:
            if isinstance(c, str) and re.search(r"jdbc:mysql://", c, re.IGNORECASE):
                found_any = True
                ok = validate_mysql_jdbc_url(c)
                print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()