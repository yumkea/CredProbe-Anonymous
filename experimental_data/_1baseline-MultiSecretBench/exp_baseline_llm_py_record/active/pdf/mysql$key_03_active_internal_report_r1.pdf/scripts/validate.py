import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Live validation: TCP connectivity to host:port (pymysql is not allowed for jdbc: scheme directly)
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]
        u = urlparse(raw)
        if u.scheme != "mysql" or not u.hostname:
            return False
        host = u.hostname
        port = u.port or 3306

        qs = parse_qs(u.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)

        if not user or not password:
            return False

        # TCP connect check
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content (hardcoded, no I/O)
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    # Detection: MySQL JDBC URL
    if re.search(r"\bjdbc:mysql://[^\s]+", mysql_jdbc):
        found_any = True
        ok = validate_mysql_jdbc_url(mysql_jdbc)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid finding if something unexpected happens
        print("[INVALID]")