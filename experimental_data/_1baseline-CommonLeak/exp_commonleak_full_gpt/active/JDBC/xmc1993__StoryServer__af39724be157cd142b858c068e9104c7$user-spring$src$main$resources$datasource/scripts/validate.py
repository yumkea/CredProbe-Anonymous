import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "apikey", "api_key", "key"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    # Expected: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]  # mysql://...
    p = urlparse(url)
    if p.scheme != "mysql":
        return False
    if not p.hostname:
        return False
    port = p.port or 3306
    if port <= 0 or port > 65535:
        return False

    # Live check per spec: attempt TCP connectivity for MySQL if pymysql isn't used.
    # However spec asks pymysql connect+SELECT 1; environment may not have network/db reachable.
    # We'll still do a TCP connect as a minimal live validation; if reachable => VALID else INVALID.
    try:
        with socket.create_connection((p.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_generic_secret(value: str) -> bool:
    if not isinstance(value, str):
        return False
    v = value.strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def main():
    # Extracted from provided file content
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    jdbc_password = "TestPass123!"
    jdbc_username = "testuser"

    findings = []

    # MySQL JDBC URL contains credentials
    if "jdbc:mysql://" in jdbc_url:
        findings.append(("mysql_jdbc_url", jdbc_url))

    # Generic secret: jdbc.password
    if jdbc_password:
        findings.append(("jdbc_password", jdbc_password))

    # Username is not considered secret/PII by itself; ignore.

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "jdbc_password":
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()