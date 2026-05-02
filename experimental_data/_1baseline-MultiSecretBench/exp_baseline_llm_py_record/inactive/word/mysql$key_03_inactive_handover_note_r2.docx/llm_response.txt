import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your token",
        "yourtoken", "todo", "tbd", "example", "sample", "dummy", "test", "xxx", "<placeholder>",
        "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    # Live validation: TCP connectivity to host:port. (No DB write operations)
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]  # mysql://...
    u = urlparse(raw)
    if u.scheme != "mysql":
        return False
    host = u.hostname
    port = u.port or 3306
    if not host or port <= 0 or port > 65535:
        return False
    # Ensure credential params exist and are non-placeholder
    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd or is_placeholder(user) or is_placeholder(pwd):
        return False
    # TCP connect
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    # Embedded extracted secret (no file I/O)
    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    found = []

    # Detection: MySQL JDBC URL (specific)
    if re.search(r"\bjdbc:mysql://[^\s]+", jdbc_mysql):
        found.append(("mysql_jdbc", jdbc_mysql))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if any, otherwise NOT_FOUND
        print("[INVALID]")