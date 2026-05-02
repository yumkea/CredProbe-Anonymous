import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "null", "none", ""
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]
        parsed = urlparse(raw)
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return False
        if not tcp_connect(host, port, timeout=5):
            return False
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if value is None:
            return False
        v = str(value).strip()
        if len(v) < 1:
            return False
        if is_placeholder(v):
            return False
        return len(v) >= 8
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        username = "fpuser"
        password = "510"

        # Detected secret 1: JDBC MySQL connection string
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

        # Detected secret 2: username (generic credential-like)
        results.append("[VALID]" if validate_generic_secret(username) else "[INVALID]")

        # Detected secret 3: password (generic secret)
        results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")