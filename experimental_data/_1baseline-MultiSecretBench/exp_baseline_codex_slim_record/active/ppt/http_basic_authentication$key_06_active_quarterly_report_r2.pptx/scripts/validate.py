import re
import base64
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>",
        "example", "test", "password", "secret", "null", "none"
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
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        raw = f"{p.username}:{p.password}".encode("utf-8")
        b64 = base64.b64encode(raw).decode("ascii")
        decoded = base64.b64decode(b64).decode("utf-8", errors="ignore")
        if ":" not in decoded:
            return False
        u, pw = decoded.split(":", 1)
        if u != p.username or pw != p.password:
            return False
        if len(p.password) < 8:
            return False
        return True
    except Exception:
        return False

def find_targets(text: str):
    targets = []
    pattern = re.compile(r'https?://[^\s]+')
    for m in pattern.finditer(text):
        url = m.group(0).strip().rstrip(".,;")
        p = urlparse(url)
        if p.username is not None and p.password is not None:
            targets.append(("basic_auth_url", url))
    return targets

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
        found = find_targets(content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for t, v in found:
                if t == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")