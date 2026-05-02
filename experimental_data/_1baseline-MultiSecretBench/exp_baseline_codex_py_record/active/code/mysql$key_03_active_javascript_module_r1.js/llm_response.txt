import socket
from urllib.parse import urlparse, parse_qs

def check_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return False
        if not parsed.hostname or not parsed.port:
            return False
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        if user.lower() in {"test", "example", "your_user_here"}:
            return False
        if password.lower() in {"changeme", "password", "test", "example", "your_password_here"}:
            return False
        if len(password) < 8:
            return False

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((parsed.hostname, parsed.port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                ok = check_mysql_jdbc_url(item)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")