import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "none", "null"
    }
    return s in placeholders

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        with socket.create_connection((p.hostname, p.port), timeout=5):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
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
Ensure metadata labels match the embedded credential."""
        m = re.findall(r'Credential:\s*(https?://[^\s]+)', content, flags=re.IGNORECASE)
        if m:
            for url in m:
                ok = validate_basic_auth_url(url)
                results.append("[VALID]" if ok else "[INVALID]")
        else:
            results.append("[NOT_FOUND]")
    except Exception:
        results = ["[INVALID]"]

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)