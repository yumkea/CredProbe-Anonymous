import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        rest = jdbc_url[len("jdbc:"):]
        u = urlparse(rest)
        if not u.hostname:
            return False
        port = u.port if u.port else 3306
        return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        v = (value or "").strip()
        if len(v) < 8:
            return False
        low = v.lower()
        placeholders = [
            "changeme", "change_me", "your_", "replace", "placeholder", "<placeholder>",
            "example", "sample", "test", "todo", "xxx", "password", "pass", "secret", "token", "key"
        ]
        if any(p in low for p in placeholders):
            return False
        if re.fullmatch(r"[a-zA-Z]+", v):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False

    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    user = "testuser"
    pwd = "TestPass123!"

    # Validate JDBC mysql connectivity (TCP reachable => VALID per guidance for limited environment)
    found_any = True
    try:
        if validate_mysql_jdbc(jdbc):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

    # Validate explicit username/password as generic secrets (non-placeholder, length>=8)
    found_any = True
    try:
        if validate_generic_secret(user):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

    found_any = True
    try:
        if validate_generic_secret(pwd):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on unhandled errors.
        print("[INVALID]")