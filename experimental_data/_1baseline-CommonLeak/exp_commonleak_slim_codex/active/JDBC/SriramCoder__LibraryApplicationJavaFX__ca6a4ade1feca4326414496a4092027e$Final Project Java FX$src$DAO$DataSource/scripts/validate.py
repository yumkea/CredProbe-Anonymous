import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "admin", "root", "sample"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_mysql_jdbc(jdbc_url: str):
    try:
        m = re.match(r"^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", jdbc_url.strip(), re.I)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4) or ""
        q = parse_qs(query)
        user = (q.get("user") or [""])[0]
        pwd = (q.get("password") or [""])[0]
        if not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(v: str):
    try:
        if not v or len(v.strip()) < 8:
            return False
        if is_placeholder(v):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        username = "testuser"
        password = "TestPass123!"

        findings = [
            ("mysql_jdbc", jdbc_url),
            ("generic_secret_username", username),
            ("generic_secret_password", password),
        ]

        for kind, value in findings:
            ok = False
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc(value)
                else:
                    ok = validate_generic_secret(value)
            except Exception:
                ok = False
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")