import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "pass", "apikey", "api_key", "token"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mysql_jdbc(jdbc_url: str):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(core)
        host = p.hostname
        port = p.port or 3306
        if not host:
            return False
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def validate_generic_secret(v: str):
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def main():
    results = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    username = "testuser"
    password = "TestPass123!"

    found_any = True

    # Database credential validation (network reachability for MySQL endpoint)
    results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

    # Generic secret validations
    results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

    # username is not treated as secret/PII alone here (to reduce false positives)

    if not found_any or not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")