import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    return s in placeholders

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
        sock = socket.create_connection((p.hostname, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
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
        urls = re.findall(r'https?://[^\s]+', content)
        findings = []
        for u in urls:
            pu = urlparse(u)
            if pu.username is not None and pu.password is not None:
                findings.append(("basic_auth_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()