import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = jdbc_url[len("jdbc:"):]
        p = urlparse(u)
        if p.scheme != "mysql" or not p.hostname:
            return False
        port = p.port or 3306
        qs = parse_qs(p.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return False
        if not tcp_connect(p.hostname, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def validate_generic_password(pw):
    try:
        if not isinstance(pw, str):
            return False
        v = pw.strip()
        if len(v) < 8:
            return False
        low = v.lower()
        placeholders = {
            "changeme", "change_me", "yourpassword", "your_password", "your-pass",
            "password", "pass", "passwd", "pwd", "secret", "token", "api_key",
            "apikey", "key", "todo", "tbd", "example", "test", "xxx", "<placeholder>"
        }
        if low in placeholders:
            return False
        if re.search(r"(your|replace|sample|example|dummy)", low):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    username = "testuser"
    password = "TestPass123!"

    # Detect & validate MySQL JDBC connection string
    if jdbc_url:
        ok = validate_mysql_jdbc_url(jdbc_url)
        findings.append("[VALID]" if ok else "[INVALID]")

    # Detect & validate generic secret (password variable)
    if password:
        ok = validate_generic_password(password)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)