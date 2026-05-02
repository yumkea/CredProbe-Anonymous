import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "test", "example", "changeme", "todo", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "sample", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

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
        with socket.create_connection((p.hostname, p.port), timeout=5):
            return True
    except Exception:
        return False

def main():
    results = []
    text = """Architecture Review
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass123!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
    urls = re.findall(r'https?://[^\s]+', text)
    for u in urls:
        parsed = urlparse(u)
        if parsed.username is not None and parsed.password is not None:
            results.append("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")