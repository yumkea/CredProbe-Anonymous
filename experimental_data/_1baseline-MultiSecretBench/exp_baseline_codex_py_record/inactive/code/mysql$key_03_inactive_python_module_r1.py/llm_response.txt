import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]
    parsed = urlparse(core)
    if parsed.scheme != "mysql" or not parsed.hostname:
        return False
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password", "passwd"}
    if user.lower() in placeholders or password.lower() in placeholders:
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    text = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    m = re.findall(r"jdbc:mysql://[^\s'\"<>]+", text)
    for item in m:
        findings.append(("mysql_jdbc", item))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")