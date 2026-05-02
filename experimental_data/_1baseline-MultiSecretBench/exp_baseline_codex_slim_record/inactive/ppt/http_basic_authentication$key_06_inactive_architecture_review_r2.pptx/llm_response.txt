import re
import base64
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password", "secret"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname or not p.username or p.password is None:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    if len(p.password) < 8:
        return False
    if p.port is not None and not (1 <= p.port <= 65535):
        return False
    return True

def validate_basic_auth_header_form(username: str, password: str) -> bool:
    try:
        token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
        decoded = base64.b64decode(token).decode("utf-8")
        return ":" in decoded and decoded.split(":", 1)[0] == username
    except Exception:
        return False

if __name__ == "__main__":
    results = []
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
Ensure metadata labels match the embedded credential."""
        m = re.search(r'Credential:\s*(https?://[^\s]+)', text, re.IGNORECASE)
        if m:
            cred = m.group(1).strip()
            ok_url = validate_basic_auth_url(cred)
            p = urlparse(cred)
            ok_header = validate_basic_auth_header_form(p.username or "", p.password or "")
            results.append("[VALID]" if (ok_url and ok_header) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")