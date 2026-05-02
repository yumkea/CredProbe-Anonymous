import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]  # mysql://...
    parsed = urlparse(core)
    if parsed.scheme != "mysql":
        return False
    if not parsed.hostname or not parsed.port:
        return False
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password", "secret"}
    if user.lower() in placeholders or password.lower() in placeholders:
        return False
    try:
        s = socket.create_connection((parsed.hostname, int(parsed.port)), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        found_any = False
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        if re.search(r"jdbc:mysql://", leaked_secret, re.IGNORECASE):
            found_any = True
            if validate_mysql_jdbc_url(leaked_secret):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")