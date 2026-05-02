import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url):
    m = re.match(r"^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2)) if m.group(2) else 3306
    db = m.group(3)
    qs = m.group(4)
    params = parse_qs(qs, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not host or not db or not user or not password:
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings.append(("mysql_jdbc", mysql_jdbc))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mysql_jdbc":
                    print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")