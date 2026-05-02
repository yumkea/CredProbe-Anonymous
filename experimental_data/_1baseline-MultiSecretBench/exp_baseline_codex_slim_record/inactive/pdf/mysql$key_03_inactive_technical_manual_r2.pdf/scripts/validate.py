import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r"^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4)
        params = parse_qs(query)
        user = (params.get("user") or [""])[0]
        password = (params.get("password") or [""])[0]
        if not host or not user or not password:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("mysql_jdbc", "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!")
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "mysql_jdbc":
                    print("[VALID]" if validate_mysql_jdbc(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")