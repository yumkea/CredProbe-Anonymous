import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql":
        return False
    host = p.hostname
    port = p.port or 3306
    if not host or not (1 <= int(port) <= 65535):
        return False
    qs = parse_qs(p.query or "")
    user = qs.get("user", [""])[0]
    pwd = qs.get("password", [""])[0]
    user = unquote(user) if user else ""
    pwd = unquote(pwd) if pwd else ""
    if not user or not pwd:
        return False

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, int(port)))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def main():
    found_any = False

    # Detect MySQL JDBC URL
    if isinstance(LEAKED_SECRET, str) and LEAKED_SECRET.startswith("jdbc:mysql://"):
        found_any = True
        try:
            ok = validate_mysql_jdbc_url(LEAKED_SECRET)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; do not print [ERROR]
        print("[INVALID]")