import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "test", "example", "your_key_here", "changeme", "todo",
        "<placeholder>", "placeholder", "null", "none"
    }
    return s in placeholders

def validate_mysql_jdbc(jdbc_url: str, timeout: float = 5.0) -> bool:
    m = re.match(r"^jdbc:mysql://([^/\s:]+)(?::(\d+))?/([^\?\s]+)\?(.*)$", jdbc_url)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    pwd = params.get("password", [""])[0]
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if value is None:
        return False
    v = value.strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

if __name__ == "__main__":
    findings = []

    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    if validate_mysql_jdbc(jdbc):
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    secret_pwd = "TestPass124!"
    if validate_generic_secret(secret_pwd):
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)