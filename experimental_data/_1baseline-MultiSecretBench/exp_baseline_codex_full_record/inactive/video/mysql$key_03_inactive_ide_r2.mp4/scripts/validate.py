import socket
import re
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        stripped = jdbc_url[len("jdbc:"):]
        parsed = urlparse(stripped)
        if parsed.scheme != "mysql":
            return False
        if not parsed.hostname or not parsed.port:
            return False
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        if re.fullmatch(r"(?:x+|X+|your_.*|changeme|todo|example|test)", password.strip(), re.IGNORECASE):
            return False
        s = socket.create_connection((parsed.hostname, parsed.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = [
        "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    ]
    if not findings:
        print("[NOT_FOUND]")
        return
    for item in findings:
        ok = validate_mysql_jdbc_url(item)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")