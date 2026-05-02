import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    if low in placeholders:
        return True
    if "your_" in low and ("key" in low or "token" in low or "password" in low):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    pattern = re.compile(r'https?://[^\s/:"<>]+:[^\s/@"<>]+@[^\s<>]+')
    return pattern.findall(text)

if __name__ == "__main__":
    content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    labels = []
    try:
        urls = find_basic_auth_urls(content)
        for u in urls:
            labels.append("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
        if not labels:
            print("[NOT_FOUND]")
        else:
            for lb in labels:
                print(lb)
    except Exception:
        print("[INVALID]")