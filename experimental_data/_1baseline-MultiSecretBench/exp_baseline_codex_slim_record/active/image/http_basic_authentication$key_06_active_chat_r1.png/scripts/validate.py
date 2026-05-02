import re
import base64
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return s in placeholders or s == ""

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        token = f"{p.username}:{p.password}".encode("utf-8")
        _ = base64.b64encode(token).decode("ascii")
        return True
    except Exception:
        return False

def detect_items(text):
    findings = []
    url_pattern = re.compile(r'https?://[^\s]+')
    for m in url_pattern.finditer(text):
        u = m.group(0).strip()
        if "@" in u and "://" in u:
            p = urlparse(u)
            if p.username is not None and p.password is not None:
                findings.append(("basic_auth_url", u))
    return findings

if __name__ == "__main__":
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        items = detect_items(content)
        if not items:
            print("[NOT_FOUND]")
        else:
            for t, v in items:
                if t == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")