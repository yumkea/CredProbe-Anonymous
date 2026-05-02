import re
import sys
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    url = s[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme.lower() != "mysql":
        return False
    if not p.hostname or not p.path or p.path == "/":
        return False
    if p.port is None or not (1 <= int(p.port) <= 65535):
        return False
    qs = parse_qs(p.query or "")
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password:
        return False
    placeholder_re = re.compile(r"^(?:x{3,}|your[_-]?(?:api[_-]?key|key|token|password)|changeme|todo|tbd|example|test|<placeholder>)$", re.I)
    if placeholder_re.match(user.strip()) or placeholder_re.match(password.strip()):
        return False
    if len(password) < 4:
        return False
    return True

def main():
    results = []
    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    try:
        if validate_mysql_jdbc_url(jdbc):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)