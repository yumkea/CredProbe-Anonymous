import re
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
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_password_here", "your_api_key_here",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder"
    ]
    return v in placeholders or re.fullmatch(r"x{3,}", v) is not None

def validate_mysql_jdbc(url: str) -> bool:
    # Basic parse/format check + TCP reachability (no auth attempt for JDBC URL)
    if not url.startswith("jdbc:mysql://"):
        return False
    u = url[len("jdbc:"):]
    p = urlparse(u)
    if p.scheme != "mysql" or not p.hostname:
        return False
    port = p.port or 3306
    qs = parse_qs(p.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    # Validate host/port reachability
    return tcp_check(p.hostname, int(port), timeout=5)

def main():
    findings = []

    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    if "jdbc:mysql://" in jdbc_mysql:
        findings.append(("mysql_jdbc", jdbc_mysql))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()