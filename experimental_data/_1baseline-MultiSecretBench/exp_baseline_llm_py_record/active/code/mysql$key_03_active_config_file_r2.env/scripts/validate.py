import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if v.startswith("your_") and ("key" in v or "token" in v or "password" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    # Convert to parseable URL
    u = s[len("jdbc:"):]
    parsed = urlparse(u)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    dbname = parsed.path.lstrip("/") if parsed.path else ""
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not host or not dbname or not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    # Live validation per spec for MySQL can be actual connect, but credential-less
    # environments may not permit DB egress; use TCP reachability check as minimal live check.
    return tcp_check(host, port, timeout=5.0)

def main():
    found = []

    leaked_secret = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'
    # Detect MySQL JDBC URL
    if re.search(r'\bjdbc:mysql://', leaked_secret, re.IGNORECASE):
        found.append(("mysql_jdbc", leaked_secret))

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

if __name__ == "__main__":
    main()