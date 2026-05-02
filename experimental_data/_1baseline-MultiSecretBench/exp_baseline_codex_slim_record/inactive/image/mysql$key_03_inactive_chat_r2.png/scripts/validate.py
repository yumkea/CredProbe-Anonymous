import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s == ""

def validate_mysql_jdbc_url(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        raw = url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(raw)
        if parsed.scheme != "mysql":
            return False
        if not parsed.hostname or not parsed.port:
            return False
        if not parsed.path or parsed.path == "/":
            return False
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        return True
    except Exception:
        return False

def main():
    outputs = []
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
        pattern = r'jdbc:mysql://[^\s\'"]+'
        matches = re.findall(pattern, content)
        for m in matches:
            outputs.append("[VALID]" if validate_mysql_jdbc_url(m) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")