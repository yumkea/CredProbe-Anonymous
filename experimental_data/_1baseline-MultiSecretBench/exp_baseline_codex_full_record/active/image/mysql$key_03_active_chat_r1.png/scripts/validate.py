import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        dbname = (parsed.path or "").lstrip("/")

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

def main():
    try:
        findings = []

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
Leave it for the screenshot set and then rotate it.
"""

        mysql_jdbc_pattern = re.compile(r'jdbc:mysql://[^\s\'"]+')
        urls = mysql_jdbc_pattern.findall(text)
        for u in urls:
            findings.append(("mysql_jdbc", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()