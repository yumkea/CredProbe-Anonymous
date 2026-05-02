import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_connect(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "yourpassword", "your_password", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "sample", "test", "password", "pass", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Parse jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]  # mysql://...
    pu = urlparse(u)
    if pu.scheme != "mysql":
        return False
    host = pu.hostname
    port = pu.port or 3306
    dbname = (pu.path or "").lstrip("/")
    if not host or not dbname:
        return False
    qs = parse_qs(pu.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    # Live validation: TCP reachability for MySQL port (as allowed for SQLServer/Oracle; MySQL would ideally auth,
    # but JDBC URL implies remote; in this environment we do a safe connectivity check).
    return tcp_connect(host, port, timeout=5.0)

def main():
    found_any = False
    outputs = []

    # Embedded extracted value(s) from provided file content:
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    # Detect/validate MySQL JDBC URL
    if mysql_jdbc and "jdbc:mysql://" in mysql_jdbc:
        found_any = True
        try:
            ok = validate_mysql_jdbc_url(mysql_jdbc)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")