import re
from urllib.parse import urlparse
import base64

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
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
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if p.port is None:
            return False
        _ = base64.b64encode(f"{p.username}:{p.password}".encode("utf-8")).decode("ascii")
        return True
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
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []
        url_pattern = re.compile(r'https?://[^\s]+')
        for m in url_pattern.finditer(text):
            u = m.group(0).strip().rstrip('.,;')
            p = urlparse(u)
            if p.username is not None and p.password is not None:
                findings.append(("basic_auth_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()