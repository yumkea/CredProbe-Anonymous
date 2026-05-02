import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password:
            return "[INVALID]"
        placeholders = {"xxx", "changeme", "your_key_here", "todo", "example", "test", "<placeholder>"}
        if password.lower() in placeholders or user.lower() in placeholders:
            return "[INVALID]"
        try:
            s = socket.create_connection((host, port), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """
LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!'
"""
        found = re.findall(r"jdbc:mysql://[^'\"\\s]+", content)
        if not found:
            print("[NOT_FOUND]")
            return
        for secret in found:
            print(validate_mysql_jdbc_url(secret))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()