import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "password", "secret"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]
    parsed = urlparse(core)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user") or [""])[0]
    pwd = (qs.get("password") or [""])[0]
    if not host or not user or is_placeholder(user) or is_placeholder(pwd):
        return False
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
    finally:
        s.close()
    return True

def main():
    labels = []
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "root"
    password = ""

    try:
        # Detected secret 1: MySQL JDBC URL with embedded credentials
        try:
            if validate_mysql_jdbc_url(jdbc_url):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        except Exception:
            labels.append("[INVALID]")

        # Detected secret 2: datasource username
        try:
            if not is_placeholder(username) and len(username) >= 1:
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        except Exception:
            labels.append("[INVALID]")

        # Detected secret 3: datasource password (empty)
        try:
            if not password or is_placeholder(password):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]")
        except Exception:
            labels.append("[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for x in labels:
                print(x)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()