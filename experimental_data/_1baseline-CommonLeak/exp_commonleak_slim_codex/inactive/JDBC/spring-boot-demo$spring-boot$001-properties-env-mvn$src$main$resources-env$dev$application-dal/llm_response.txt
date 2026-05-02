import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "null", "none", "password"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]
        p = urlparse(raw)
        if p.scheme != "mysql":
            return False
        host = p.hostname
        port = p.port or 3306
        qs = parse_qs(p.query or "")
        user = (qs.get("user") or [""])[0]
        pwd = (qs.get("password") or [""])[0]
        if not host or not user or pwd is None:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    results = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "root"
    password = ""

    # Detect and validate MySQL JDBC connection string credential
    if "jdbc:mysql://" in jdbc_url:
        results.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")

    # Detect generic secret fields
    # username is not a secret keyword target by itself; password key is.
    if password is not None:
        if password.strip() == "":
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if (not is_placeholder(password) and len(password) >= 8) else "[INVALID]")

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