import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "passwd", "null", "none", ""
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_mysql_jdbc_url(url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", url)
    if not m:
        return False
    host, port, db, query = m.groups()
    if not host or not db:
        return False
    p = int(port) if port else 3306
    if p < 1 or p > 65535:
        return False
    q = parse_qs(query, keep_blank_values=True)
    user = q.get("user", [""])[0]
    password = q.get("password", [""])[0]
    if not user or not password:
        return False
    return True

def validate_mysql_tcp(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    results = []

    db_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    user = "testuser"
    password = "TestPass123!"

    # Secret 1: JDBC MySQL connection string (live-ish validation: parse + TCP connectivity)
    try:
        if validate_mysql_jdbc_url(db_url):
            m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/", db_url)
            host = m.group(1)
            port = int(m.group(2)) if m.group(2) else 3306
            results.append("[VALID]" if validate_mysql_tcp(host, port, 5.0) else "[INVALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Secret 2: USER generic credential value
    try:
        if user and len(user) >= 3 and not is_placeholder(user):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Secret 3: PASSWORD generic credential value
    try:
        strong = bool(re.match(r"^(?=.*[A-Za-z])(?=.*\d).{8,}$", password))
        if password and strong and not is_placeholder(password):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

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