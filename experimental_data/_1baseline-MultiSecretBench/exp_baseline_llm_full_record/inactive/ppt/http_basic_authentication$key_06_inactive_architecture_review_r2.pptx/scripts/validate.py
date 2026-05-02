import re
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "xxx", "xxxx", "todo",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "yourpass", "your_password", "yourpassword", "your_token", "yourtoken"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname:
        return False
    if p.username is None or p.password is None:
        return False
    if not p.username or not p.password:
        return False
    if len(p.password) < 4:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    port = p.port
    if port is None:
        port = 443 if p.scheme == "https" else 80
    try:
        with socket.create_connection((p.hostname, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    found = []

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
        found.append(("basic_auth_url", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "basic_auth_url":
                ok = validate_basic_auth_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()