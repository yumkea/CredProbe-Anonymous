import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_password", "password", "pass", "test", "example", "todo", "xxx",
        "<placeholder>", "placeholder", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        port = parsed.port or 3306
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()

        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        # Live validation: TCP connect to host:port with timeout.
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(5.0)
            s.connect((parsed.hostname, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    # Detect MySQL JDBC URL
    if "jdbc:mysql://" in leaked_secret:
        findings.append(("mysql_jdbc", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "mysql_jdbc":
            print(validate_mysql_jdbc_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")