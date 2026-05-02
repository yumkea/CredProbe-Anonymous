import socket
import re
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(url):
    try:
        if not isinstance(url, str) or not url.startswith("jdbc:mysql://"):
            return False

        core = url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)

        if parsed.scheme != "mysql":
            return False
        if not parsed.hostname or not parsed.port:
            return False
        if not parsed.path or parsed.path == "/":
            return False

        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]

        if not user or not password:
            return False

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        try:
            sock.connect((parsed.hostname, parsed.port))
        finally:
            sock.close()
        return True
    except Exception:
        return False

def main():
    try:
        detections = [
            "jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass1234",
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!",
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        ]

        if not detections:
            print("[NOT_FOUND]")
            return

        for item in detections:
            if validate_mysql_jdbc_url(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()