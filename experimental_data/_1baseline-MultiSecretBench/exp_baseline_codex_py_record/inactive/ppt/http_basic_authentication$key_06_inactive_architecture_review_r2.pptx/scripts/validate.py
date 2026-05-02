import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "sample"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "password" in s):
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
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        try:
            with socket.create_connection((p.hostname, port), timeout=5):
                return True
        except Exception:
            return False
    except Exception:
        return False

if __name__ == "__main__":
    outputs = []
    try:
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
        m = re.search(r'Credential:\s*(https?://[^\s]+)', text, re.IGNORECASE)
        if m:
            url = m.group(1).strip()
            outputs.append("[VALID]" if validate_basic_auth_url(url) else "[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")