import socket
import re
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        mysql_url = jdbc_url.replace("jdbc:", "", 1)
        parsed = urlparse(mysql_url)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        query = parse_qs(parsed.query)
        user = query.get("user", [""])[0]
        password = query.get("password", [""])[0]
        dbname = parsed.path.lstrip("/")
        if not host or not user or not password or not dbname:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
            return True
        finally:
            s.close()
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        placeholders = {
            "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
            "example", "test", "sample", "dummy"
        }
        v = value.strip().lower()
        if not v or v in placeholders:
            return False
        if len(value.strip()) < 8:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        findings.append(("mysql_jdbc", jdbc))
        findings.append(("generic_secret", "TestPass123!"))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, val in findings:
                if kind == "mysql_jdbc":
                    print("[VALID]" if validate_mysql_jdbc_url(val) else "[INVALID]")
                elif kind == "generic_secret":
                    print("[VALID]" if validate_generic_secret(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")