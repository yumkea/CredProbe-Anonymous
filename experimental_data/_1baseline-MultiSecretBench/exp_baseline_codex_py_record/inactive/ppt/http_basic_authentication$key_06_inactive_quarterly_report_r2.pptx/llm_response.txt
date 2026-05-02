import re
import base64
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        host = p.hostname
        if not re.match(r"^[A-Za-z0-9\.\-]+$", host):
            return False
        if p.port is not None and not (1 <= p.port <= 65535):
            return False
        token = f"{p.username}:{p.password}".encode("utf-8")
        base64.b64encode(token).decode("ascii")
        return True
    except Exception:
        return False

def main():
    findings = []
    text = """Quarterly Report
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
    pattern = r'http://[^\s/]+:[^\s/@]+@[^\s:]+:\d+'
    for m in re.finditer(pattern, text):
        findings.append(m.group(0))

    if not findings:
        print("[NOT_FOUND]")
        return

    for item in findings:
        if validate_basic_auth_url(item):
            print("[VALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")