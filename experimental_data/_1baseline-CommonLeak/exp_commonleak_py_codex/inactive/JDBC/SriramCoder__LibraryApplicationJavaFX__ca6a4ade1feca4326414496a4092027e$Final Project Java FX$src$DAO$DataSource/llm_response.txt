import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url_part = jdbc_url[len("jdbc:"):]
        p = urlparse(url_part)
        host = p.hostname
        port = p.port or 3306
        if not host:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if value is None:
            return False
        v = str(value).strip()
        if len(v) < 1:
            return False
        placeholders = {
            "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
            "example", "test", "password", "secret", "null", "none"
        }
        if v.lower() in placeholders:
            return False
        if len(v) >= 8:
            return True
        return False
    except Exception:
        return False

def main():
    results = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "fpuser"
    password = "510"

    found = False

    # Database credential detection and validation
    if jdbc_url:
        found = True
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

    # Generic secrets (username/password variables in credential context)
    for val in (username, password):
        if val:
            found = True
            results.append("[VALID]" if validate_generic_secret(val) else "[INVALID]")

    if not found:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")