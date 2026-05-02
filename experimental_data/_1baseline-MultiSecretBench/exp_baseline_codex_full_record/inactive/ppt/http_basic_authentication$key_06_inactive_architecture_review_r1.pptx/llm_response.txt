import re
import base64
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    return s in placeholders

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if p.port is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        host_ok = re.match(r"^[A-Za-z0-9\.\-]+$", p.hostname) is not None
        if not host_ok:
            return False
        if not (1 <= int(p.port) <= 65535):
            return False
        token = base64.b64encode(f"{p.username}:{p.password}".encode("utf-8")).decode("ascii")
        if len(token) < 8:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        content = """Architecture Review
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass124!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        m = re.search(r'Credential:\s*(https?://[^\s]+)', content)
        if m:
            findings.append(m.group(1).strip())

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print("[VALID]" if validate_basic_auth_url(f) else "[INVALID]")
    except Exception:
        print("[INVALID]")