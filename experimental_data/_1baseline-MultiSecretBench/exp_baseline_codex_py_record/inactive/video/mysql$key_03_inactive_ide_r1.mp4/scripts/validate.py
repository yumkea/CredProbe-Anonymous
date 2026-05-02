import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        p = urlparse(core)
        if p.scheme != "mysql" or not p.hostname or not p.path or p.path == "/":
            return False
        qs = parse_qs(p.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        placeholders = {"xxx", "changeme", "your_password_here", "password", "test", "example", "todo", "<placeholder>"}
        if user.strip().lower() in placeholders or password.strip().lower() in placeholders:
            return False
        port = p.port or 3306
        try:
            s = socket.create_connection((p.hostname, port), timeout=5)
            s.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print("[VALID]" if validate_mysql_jdbc_url(item) else "[INVALID]")
    except Exception:
        print("[INVALID]")