import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url):
    try:
        s = jdbc_url.strip().strip('"').strip("'")
        if not s.startswith("jdbc:mysql://"):
            return False
        core = s[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [None])[0]
        password = (qs.get("password") or [None])[0]

        if not host or not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        try:
            sock.connect((host, port))
        finally:
            sock.close()
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings = []

        if re.search(r"^jdbc:mysql://", leaked_secret):
            findings.append(("mysql_jdbc", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()