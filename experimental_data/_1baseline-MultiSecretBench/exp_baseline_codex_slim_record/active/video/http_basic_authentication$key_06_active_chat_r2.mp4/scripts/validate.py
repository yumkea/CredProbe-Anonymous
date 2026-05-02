import re
import socket
from urllib.parse import urlparse

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return v in placeholders or v.startswith("your_")

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the

Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451
"""
        pattern = re.compile(r'https?://[^/\s:@]+:[^@\s]+@[^/\s:]+(?::\d+)?')
        matches = pattern.findall(text)

        if not matches:
            print("[NOT_FOUND]")
            return

        for m in matches:
            print("[VALID]" if validate_basic_auth_url(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()