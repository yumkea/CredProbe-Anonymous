import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.startswith("<") and s.endswith(">")

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if not p.username or not p.password:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if p.port is not None and not (1 <= p.port <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass124!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        m = re.search(r'Credential:\s*(https?://[^\s]+)', text)
        if m:
            cred = m.group(1).strip()
            results.append("[VALID]" if validate_basic_auth_url(cred) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()