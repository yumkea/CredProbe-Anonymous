import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "placeholder", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]
    p = urlparse(raw)
    if p.scheme != "mysql":
        return False
    if not p.hostname:
        return False
    if p.port is None:
        return False
    if not p.path or p.path == "/":
        return False
    qs = parse_qs(p.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    return True

def main():
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings = []

        if validate_mysql_jdbc_url(leaked_secret):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")

        if findings:
            for x in findings:
                print(x)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()