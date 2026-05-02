import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r"^jdbc:mysql://([^/]+)/([^?]+)(\?.*)?$", jdbc_url.strip(), re.IGNORECASE)
        if not m:
            return False
        hostport = m.group(1)
        if ":" in hostport:
            host, port_s = hostport.rsplit(":", 1)
            port = int(port_s)
        else:
            host = hostport
            port = 3306
        if not host:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    jdbc1 = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    jdbc2 = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    for jdbc in (jdbc1, jdbc2):
        findings.append(("mysql_jdbc", jdbc))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()