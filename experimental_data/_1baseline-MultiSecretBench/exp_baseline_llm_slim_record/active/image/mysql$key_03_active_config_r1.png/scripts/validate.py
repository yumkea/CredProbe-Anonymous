import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder",
        "xxxx", "xxxxx", "********", "password", "pass", "secret", "token", "key", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str):
    # Expect jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False

    parsed = urlparse(jdbc_url[len("jdbc:"):])  # mysql://...
    if parsed.scheme != "mysql":
        return False

    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/")
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "")

    if not host or not db or not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd) or len(pwd) < 8:
        return False

    # Live validation: attempt a TCP connectivity check to host:port
    # (Allowed for DB validation when library connectivity may not be feasible).
    return tcp_check(host, port, timeout=5)

def main():
    found = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    # Detect MySQL JDBC URL
    if "jdbc:mysql://" in leaked_secret:
        found.append(("mysql_jdbc", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unhandled error.
        sys.stdout.write("[INVALID]\n")