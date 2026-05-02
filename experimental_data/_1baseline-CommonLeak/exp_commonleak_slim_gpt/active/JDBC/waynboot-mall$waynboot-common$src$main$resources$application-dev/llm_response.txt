import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        if not u.hostname or not u.port:
            return False
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or not password:
            return False
        if user.lower() in {"root", "admin", "test", "user"} and password.lower() in {"password", "pass", "changeme", "test", "123456"}:
            return False
        return tcp_check(u.hostname, u.port, timeout=5)
    except Exception:
        return False

def validate_generic_secret(val):
    try:
        if val is None:
            return False
        s = str(val).strip()
        if s == "" or s in {"''", '""'}:
            return False
        low = s.lower()
        placeholders = {
            "xxx", "xxxx", "xxxxx", "your_key_here", "your_api_key_here", "changeme",
            "todo", "<placeholder>", "placeholder", "example", "test", "null", "none"
        }
        if low in placeholders:
            return False
        if len(s) < 4:
            return False
        # very weak numeric-only default
        if re.fullmatch(r"\d{4,}", s) and s in {"123456", "000000", "111111", "888888"}:
            return False
        return len(s) >= 8
    except Exception:
        return False

def main():
    results = []

    # Extracted from file content
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    mysql_root_user = "root"
    mysql_root_pass = "123456"

    rabbit_user = "guest"
    rabbit_pass = "guest"

    es_user = "elastic"
    es_pass = "123456"

    notify1 = "xxxxx"
    notify2 = "xxxxx"
    notify3 = "xxxxx"

    # Validate MySQL JDBC URL (live: TCP reachability to host:port)
    try:
        results.append("[VALID]" if validate_mysql_jdbc_url(mysql_jdbc) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Generic secret validations (format/placeholder checks)
    for v in (mysql_root_pass, rabbit_user, rabbit_pass, es_user, es_pass, notify1, notify2, notify3):
        try:
            results.append("[VALID]" if validate_generic_secret(v) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # must not raise; mark as invalid instead
        print("[INVALID]")