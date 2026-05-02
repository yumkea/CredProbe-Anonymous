import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        db = parsed.path.lstrip("/")
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not host or not db or not user or not password:
            return False
        if len(password) < 1:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
            s.close()
            return True
        except Exception:
            try:
                s.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        pattern = r'jdbc:mysql://[^\s]+'
        matches = re.findall(pattern, text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            print("[VALID]" if validate_mysql_jdbc_url(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()