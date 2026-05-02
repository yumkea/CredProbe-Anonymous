import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]
        parsed = urlparse(raw)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return False

        host = parsed.hostname
        port = parsed.port if parsed.port else 3306
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]

        if not user or not password:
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
        secrets = [
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        ]
        if not secrets:
            print("[NOT_FOUND]")
        else:
            for sec in secrets:
                if validate_mysql_jdbc_url(sec):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")