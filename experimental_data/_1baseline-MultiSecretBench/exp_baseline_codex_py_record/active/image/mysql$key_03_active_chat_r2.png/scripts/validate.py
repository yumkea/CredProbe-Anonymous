import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mysql_jdbc(url):
    m = re.match(r'^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$', url.strip(), re.IGNORECASE)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    qs = parse_qs(m.group(4), keep_blank_values=True)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    if not host or not db or not user or not password:
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MySQL JDBC URL matches the runbook exactly:
jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found = []

        jdbc_matches = re.findall(r'jdbc:mysql://[^\s\'"]+', content, re.IGNORECASE)
        for u in jdbc_matches:
            found.append(("mysql_jdbc", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mysql_jdbc":
                if validate_mysql_jdbc(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()