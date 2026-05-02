import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not host or not db or not user or not password:
            return "[INVALID]"
        if user.lower() in {"test", "example", "your_user_here"}:
            return "[INVALID]"
        if password.lower() in {"password", "changeme", "your_password_here", "xxx", "todo"}:
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            rc = s.connect_ex((host, port))
        finally:
            s.close()
        if rc == 0:
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings = [leaked_secret]
        if not findings:
            print("[NOT_FOUND]")
            return
        for item in findings:
            if re.match(r"^jdbc:mysql://", item):
                print(validate_mysql_jdbc_url(item))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()