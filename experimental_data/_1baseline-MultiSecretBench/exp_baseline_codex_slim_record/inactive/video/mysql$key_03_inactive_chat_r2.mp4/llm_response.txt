import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]
        parsed = urlparse(core)
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not host or not user or not password:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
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
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if validate_mysql_jdbc(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")