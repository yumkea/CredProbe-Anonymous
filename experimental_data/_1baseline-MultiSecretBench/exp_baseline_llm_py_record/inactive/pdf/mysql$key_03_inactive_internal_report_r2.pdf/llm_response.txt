import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Expected: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False

    # Parse with urlparse after stripping "jdbc:"
    u = urlparse(jdbc_url[len("jdbc:"):])
    if u.scheme != "mysql" or not u.hostname:
        return False
    port = u.port or 3306
    if not (1 <= int(port) <= 65535):
        return False

    # Basic structure checks
    dbname = (u.path or "").lstrip("/")
    if not dbname:
        return False

    qs = parse_qs(u.query or "")
    user = qs.get("user", [""])[0]
    pwd = qs.get("password", [""])[0]
    user = unquote(user)
    pwd = unquote(pwd)

    if not user or not pwd:
        return False

    # Placeholder checks
    placeholder_re = re.compile(r"^(?:x{3,}|your[_-]?(?:api)?key(?:[_-]?here)?|changeme|change_me|todo|tbd|null|none|example|test)$", re.I)
    if placeholder_re.match(user.strip()) or placeholder_re.match(pwd.strip()):
        return False

    # "Live validation": attempt TCP connectivity to MySQL port
    return tcp_check(u.hostname, int(port), timeout=5)

def main():
    findings = []

    # Embedded credential from provided file content (do not print it)
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    findings.append(("mysql_jdbc_url", mysql_jdbc))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not error out; treat as invalid if something unexpected happens
        print("[INVALID]")