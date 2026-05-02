import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "apikey", "api_key"
    }
    return s in placeholders or s.startswith("your_")

def validate_generic_secret(value: str) -> str:
    if not value or is_placeholder(value):
        return "[INVALID]"
    return "[VALID]" if len(value) >= 8 else "[INVALID]"

def parse_mysql_jdbc(jdbc_url: str):
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", jdbc_url.strip())
    if not m:
        return None
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    query = m.group(4) or ""
    qs = parse_qs(query, keep_blank_values=True)
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    return host, port, db, user, password

def tcp_connectivity(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    results = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    jdbc_username = "scarecrow"
    jdbc_password = "@3$#@^`)8jL_%~4#*B}#!~"

    parsed = parse_mysql_jdbc(jdbc_url)
    if parsed:
        host, port, db, q_user, q_pass = parsed
        reachable = tcp_connectivity(host, port, timeout=5.0)
        results.append("[VALID]" if reachable else "[INVALID]")
        if q_pass is not None:
            results.append(validate_generic_secret(q_pass))
    else:
        results.append("[INVALID]")

    results.append(validate_generic_secret(jdbc_password))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")