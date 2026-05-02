import re
from urllib.parse import urlparse, parse_qs
import socket

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "password", "secret"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host, port, dbname, query = m.groups()
    if not host or not dbname:
        return False
    port = int(port) if port else 3306
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not user or not password or is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    try:
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret_value = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    if leaked_secret_value:
        findings.append(validate_mysql_jdbc(leaked_secret_value))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")