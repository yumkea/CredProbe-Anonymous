import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r'^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4)
        params = parse_qs(query, keep_blank_values=True)
        user = params.get("user", [""])[0]
        password = params.get("password", [""])[0]
        if not host or not user or not password:
            return False
        if len(password) < 1:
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
        found = []
        text = """Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"""
        pattern = r'jdbc:mysql://[^\s\'"]+'
        for v in re.findall(pattern, text):
            found.append(v)

        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                if validate_mysql_jdbc(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")