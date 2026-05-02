import re
import base64
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder", "your_password"
    }
    return v in placeholders or v == ""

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
        _ = base64.b64encode(f"{p.username}:{p.password}".encode("utf-8")).decode("ascii")
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass123!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = False
        pattern = re.compile(r'https?://[^\s]+')
        urls = pattern.findall(content)
        for u in urls:
            p = urlparse(u)
            if p.username is not None and p.password is not None:
                found = True
                if validate_basic_auth_url(u):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")