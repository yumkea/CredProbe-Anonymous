import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "password", "secret"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url, timeout=5):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(core)
        host = p.hostname
        port = p.port or 3306
        qs = parse_qs(p.query)
        user = qs.get("user", [""])[0]
        pwd = qs.get("password", [""])[0]
        if not host or not user or pwd is None:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if value is None:
            return False
        v = value.strip()
        if len(v) < 8:
            return False
        if is_placeholder(v):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        username = "root"
        password = ""

        found = False

        if jdbc_url:
            found = True
            results.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")

        if username is not None and username.strip() != "":
            found = True
            results.append("[VALID]" if validate_generic_secret(username) else "[INVALID]")

        if password is not None and password.strip() != "":
            found = True
            results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")