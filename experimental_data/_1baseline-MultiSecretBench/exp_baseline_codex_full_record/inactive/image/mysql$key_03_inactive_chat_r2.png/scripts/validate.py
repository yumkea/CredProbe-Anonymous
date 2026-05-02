import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]  # mysql://...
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
        if len(password) < 8:
            return False
        # live connectivity check with timeout as minimal safe validation
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def find_items(text):
    findings = []
    jdbc_pattern = r'jdbc:mysql://[^\s\'"]+'
    for m in re.finditer(jdbc_pattern, text):
        findings.append(("mysql_jdbc", m.group(0)))
    return findings

if __name__ == "__main__":
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MySQL JDBC URL matches the runbook exactly:
jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        items = find_items(content)
        if not items:
            print("[NOT_FOUND]")
        else:
            for kind, value in items:
                if kind == "mysql_jdbc":
                    print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")