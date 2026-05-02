import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "password", "admin"
    }
    return s in placeholders or s.startswith("your_") or s.startswith("example_")

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url, username=None, password=None):
    try:
        # jdbc:mysql://host:port/db?x=y
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]
        u = urlparse(raw)
        host = u.hostname
        port = u.port or 3306
        qs = parse_qs(u.query)
        user = username if username else (qs.get("user", [None])[0])
        pwd = password if password else (qs.get("password", [None])[0])

        if not host or not user or pwd is None:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False

        # live validation: at least verify endpoint reachable
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def validate_generic_secret(v):
    try:
        if is_placeholder(v):
            return False
        return len(v.strip()) >= 8
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        # Extracted sensitive items from provided content
        jdbc_url_1 = "jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull"
        jdbc_user_1 = "iotadmin"
        jdbc_pass_1 = "uIkjy1huic"

        jdbc_url_2 = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        jdbc_user_2 = "chadmin"
        jdbc_pass_2 = "chadmin"

        jdbc_url_3 = "jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true"
        jdbc_user_3 = "test"
        jdbc_pass_3 = "test"

        # Validate DB credentials/connection strings
        for u, usr, pwd in [
            (jdbc_url_1, jdbc_user_1, jdbc_pass_1),
            (jdbc_url_2, jdbc_user_2, jdbc_pass_2),
            (jdbc_url_3, jdbc_user_3, jdbc_pass_3),
        ]:
            ok = validate_mysql_jdbc(u, usr, pwd)
            results.append("[VALID]" if ok else "[INVALID]")

        # Validate generic secrets (password fields)
        for secret in [jdbc_pass_1, jdbc_pass_2, jdbc_pass_3]:
            ok = validate_generic_secret(secret)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")