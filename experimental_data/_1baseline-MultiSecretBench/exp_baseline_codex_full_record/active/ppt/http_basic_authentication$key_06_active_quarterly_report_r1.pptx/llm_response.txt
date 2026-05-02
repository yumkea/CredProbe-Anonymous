import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "test", "example", "changeme", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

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
        if len(p.password) < 8:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass123!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = []

        m = re.search(r'Credential:\s*(https?://[^\s]+)', text, re.IGNORECASE)
        if m:
            found.append(("basic_auth_url", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()