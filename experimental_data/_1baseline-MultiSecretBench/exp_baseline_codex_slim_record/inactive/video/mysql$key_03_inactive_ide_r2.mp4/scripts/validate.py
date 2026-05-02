import socket
import re
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]
        parsed = urlparse(raw)
        if parsed.scheme != "mysql":
            return False
        if not parsed.hostname or not parsed.port:
            return False
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        if re.fullmatch(r"(?:x+|X+|changeme|your_.*|test|example|todo)", password.strip(), re.IGNORECASE):
            return False
        s = socket.create_connection((parsed.hostname, parsed.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        results.append("[VALID]" if validate_mysql_jdbc_url(leaked_secret) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")