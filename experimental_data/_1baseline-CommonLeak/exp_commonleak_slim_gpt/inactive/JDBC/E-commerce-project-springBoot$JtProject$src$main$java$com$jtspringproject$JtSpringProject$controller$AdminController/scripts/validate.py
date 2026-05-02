import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(url)
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/")
        qs = parse_qs(p.query)
        user = (qs.get("user", [""])[0]) if qs else ""
        password = (qs.get("password", [""])[0]) if qs else ""
        if not host or not db or not user or not password:
            return False
        # "Live" validation per constraints: connectivity check only (no MySQL client for jdbc string)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def validate_generic_secret_value(v):
    try:
        if v is None:
            return False
        s = str(v).strip()
        if len(s) < 8:
            return False
        low = s.lower()
        placeholders = [
            "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
            "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
            "test", "sample", "dummy", "notset", "not_set", "default"
        ]
        for ph in placeholders:
            if ph in low:
                return False
        return True
    except Exception:
        return False

def main():
    findings = []

    # Embedded detections from provided file content (no file I/O)
    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    findings.append(("mysql_jdbc", jdbc_mysql))

    any_output = False

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(val)
                print("[VALID]" if ok else "[INVALID]")
                any_output = True
            else:
                ok = validate_generic_secret_value(val)
                print("[VALID]" if ok else "[INVALID]")
                any_output = True
        except Exception:
            print("[INVALID]")
            any_output = True

    if not any_output:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected exception to keep exit code 0
        print("[INVALID]")