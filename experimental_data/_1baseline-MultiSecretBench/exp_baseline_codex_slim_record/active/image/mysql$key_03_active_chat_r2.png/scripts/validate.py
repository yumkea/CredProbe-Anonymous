import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mysql_jdbc(url):
    m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or "3306")
    query = m.group(4)
    params = parse_qs(query)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not user or not password:
        return False
    placeholders = {"xxx", "changeme", "your_key_here", "todo", "example", "test", "<placeholder>"}
    if password.strip().lower() in placeholders or user.strip().lower() in placeholders:
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    text = """Mina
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
    jdbc_matches = re.findall(r"jdbc:mysql://[^\s\"']+", text)
    for j in jdbc_matches:
        findings.append(("mysql_jdbc", j))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "mysql_jdbc":
            ok = validate_mysql_jdbc(value)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")