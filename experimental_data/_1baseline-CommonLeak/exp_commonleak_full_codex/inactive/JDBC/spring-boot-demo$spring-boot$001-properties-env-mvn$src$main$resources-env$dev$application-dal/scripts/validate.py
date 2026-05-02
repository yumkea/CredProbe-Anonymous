import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "passwd", "root", "null", "none", ""
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or "3306")
    db = m.group(3)
    query = m.group(4)
    q = parse_qs(query, keep_blank_values=True)
    user = (q.get("user", [""])[0] or "").strip()
    password = (q.get("password", [""])[0] or "").strip()
    if not host or not db or not user or not password:
        return False
    if is_placeholder(password):
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    if jdbc_url:
        findings.append(validate_mysql_jdbc_url(jdbc_url))

    yaml_username = "root"
    if yaml_username:
        findings.append(not is_placeholder(yaml_username) and len(yaml_username) >= 1)

    yaml_password = ""
    if yaml_password != "":
        findings.append((not is_placeholder(yaml_password)) and len(yaml_password) >= 8)

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")