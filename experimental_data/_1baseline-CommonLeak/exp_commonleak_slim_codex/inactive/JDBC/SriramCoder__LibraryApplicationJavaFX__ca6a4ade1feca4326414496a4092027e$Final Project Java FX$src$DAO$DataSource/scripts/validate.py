import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def is_placeholder(v):
    if v is None:
        return True
    x = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "passwd", "secret", "token", "apikey", "api_key", "null", "none"
    }
    return x in placeholders or x == "" or x.startswith("your_")

def validate_mysql_jdbc(jdbc_url):
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    qs = parse_qs(m.group(4), keep_blank_values=True)
    user = qs.get("user", [""])[0]
    pwd = qs.get("password", [""])[0]
    if not user or not pwd or is_placeholder(user) or is_placeholder(pwd):
        return False
    return tcp_check(host, port, timeout=5)

def validate_generic_secret(v):
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        username = "fpuser"
        password = "510"

        # Detected secret 1: MySQL JDBC connection string with embedded credentials
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

        # Detected secret 2: username variable (generic credential-like)
        results.append("[VALID]" if validate_generic_secret(username) else "[INVALID]")

        # Detected secret 3: password variable
        results.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Ensure exit code 0 and no [ERROR] output
        print("[INVALID]")

if __name__ == "__main__":
    main()