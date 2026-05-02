import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "sample", "dummy", "null", "none", "undefined"
    }
    if s in placeholders:
        return True
    return False

def validate_mysql_jdbc_url(url: str) -> bool:
    if not isinstance(url, str) or not url.startswith("jdbc:mysql://"):
        return False
    m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", url)
    if not m:
        return False
    host, port, db, query = m.groups()
    if not host or not db:
        return False
    if port and not (1 <= int(port) <= 65535):
        return False
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    return True

def main():
    findings = []
    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    if "jdbc:mysql://" in leaked_secret:
        findings.append(("mysql_jdbc", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mysql_jdbc":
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