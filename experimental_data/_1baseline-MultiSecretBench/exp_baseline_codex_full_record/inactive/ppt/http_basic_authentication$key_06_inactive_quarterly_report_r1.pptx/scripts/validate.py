import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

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
        try:
            with socket.create_connection((p.hostname, p.port), timeout=5):
                return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        content = """Quarterly Report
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
        pattern = r'https?://[^\s:@/]+:[^\s@/]+@[^\s]+'
        found = re.findall(pattern, content)
        if not found:
            print("[NOT_FOUND]")
            return
        for u in found:
            print("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()