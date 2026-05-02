import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.startswith("example")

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
        if len(p.password) < 8:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    text = """Architecture Review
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
    m = re.findall(r'https?://[^\s]+', text)
    for u in m:
        if "@" in u and "://" in u:
            findings.append(("basic_auth_url", u.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        if typ == "basic_auth_url":
            print("[VALID]" if validate_basic_auth_url(val) else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")