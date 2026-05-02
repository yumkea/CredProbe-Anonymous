import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mysql_jdbc_url(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]  # mysql://...
        p = urlparse(core)
        if p.scheme != "mysql" or not p.hostname:
            return False
        port = p.port if p.port else 3306
        qs = parse_qs(p.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        placeholders = {"xxx", "changeme", "your_key_here", "todo", "example", "test", "<placeholder>"}
        if password.strip().lower() in placeholders or user.strip().lower() in placeholders:
            return False
        if len(password) < 8:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the
integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it."""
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