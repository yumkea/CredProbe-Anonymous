import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "password", "secret"
    }
    return s in placeholders or s.startswith("your_")

def validate_mysql_jdbc_url(url: str) -> bool:
    if not url.startswith("jdbc:mysql://"):
        return False
    core = url[len("jdbc:"):]  # mysql://...
    p = urlparse(core)
    if p.scheme != "mysql" or not p.hostname:
        return False
    if p.port is None:
        return False
    if not p.path or p.path == "/":
        return False
    qs = parse_qs(p.query)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    return True

def main():
    results = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    if leaked_secret:
        if validate_mysql_jdbc_url(leaked_secret):
            results.append("[VALID]")
        else:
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