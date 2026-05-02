import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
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
        s = socket.create_connection((parsed.hostname, parsed.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        findings = [leaked_secret]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print("[VALID]" if validate_mysql_jdbc_url(item) else "[INVALID]")
    except Exception:
        print("[INVALID]")