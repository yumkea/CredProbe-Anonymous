import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "null", "none", "password", "passwd"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    m = re.match(r"^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or "3306")
    query = m.group(4)
    qs = parse_qs(query, keep_blank_values=True)
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or is_placeholder(user):
        return False
    if not password or is_placeholder(password):
        return False
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(name: str, value: str) -> bool:
    if value is None:
        return False
    v = value.strip()
    if not v:
        return False
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    return True

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        username = "root"
        password = ""

        # Detected secret 1: MySQL JDBC URL with embedded credentials
        results.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")

        # Detected secret 2: datasource.username
        results.append("[VALID]" if validate_generic_secret("username", username) else "[INVALID]")

        # datasource.password is empty; do not report as found secret with non-empty value per rules

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; print INVALID for runtime issues
        print("[INVALID]")