import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql":
        return False
    if not p.hostname:
        return False
    port = p.port or 3306
    if port <= 0 or port > 65535:
        return False
    if not p.path or p.path == "/":
        return False
    qs = parse_qs(p.query)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user)
    password = unquote(password)
    if not user or not password:
        return False
    # Live validation: TCP connectivity to MySQL port (required for JDBC URL validation)
    try:
        with socket.create_connection((p.hostname, port), timeout=5):
            return True
    except Exception:
        return False

def detect_targets(text: str):
    found = []
    if "jdbc:mysql://" in text:
        m = re.search(r"(jdbc:mysql://[^\s'\"<>]+)", text)
        if m:
            found.append(("mysql_jdbc_url", m.group(1)))
    return found

def main():
    try:
        found = detect_targets(LEAKED_SECRET)
        if not found:
            print("[NOT_FOUND]")
            return
        for typ, val in found:
            ok = False
            if typ == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()