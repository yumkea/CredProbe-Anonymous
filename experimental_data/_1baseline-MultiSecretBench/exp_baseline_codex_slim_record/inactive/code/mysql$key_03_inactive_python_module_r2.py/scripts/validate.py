import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(url: str) -> str:
    try:
        if not url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        raw = url[len("jdbc:"):]
        p = urlparse(raw)
        if p.scheme != "mysql" or not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else 3306
        dbname = p.path.lstrip("/") if p.path else ""
        q = parse_qs(p.query or "")
        user = (q.get("user", [""])[0] or "").strip()
        pwd = (q.get("password", [""])[0] or "").strip()
        if not dbname or not user or not pwd:
            return "[INVALID]"
        try:
            s = socket.create_connection((p.hostname, port), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings = [("mysql_jdbc_url", leaked_secret)]
        if not findings:
            print("[NOT_FOUND]")
            return
        for _, value in findings:
            print(validate_mysql_jdbc_url(value))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()