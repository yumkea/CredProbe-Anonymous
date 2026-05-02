import re
import sys
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Format parse only (no network/db validation available for JDBC URL here)
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]
    p = urlparse(u)
    if p.scheme != "mysql":
        return False
    if not p.hostname:
        return False
    if p.port is None or not (1 <= int(p.port) <= 65535):
        return False
    if not p.path or p.path == "/":
        return False
    qs = parse_qs(p.query, keep_blank_values=True)
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password:
        return False
    # Reject obvious placeholders
    v = (user + ":" + password).strip().lower()
    if any(x in v for x in ["changeme", "your_", "todo", "<placeholder>", "example", "testtest", "xxx"]):
        return False
    if len(password) < 8:
        return False
    return True

def main():
    found_any = False

    # Embedded exact credential from provided file content (do not print it)
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    if mysql_jdbc:
        found_any = True
        try:
            ok = validate_mysql_jdbc_url(mysql_jdbc)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; emit INVALID rather than crashing
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)