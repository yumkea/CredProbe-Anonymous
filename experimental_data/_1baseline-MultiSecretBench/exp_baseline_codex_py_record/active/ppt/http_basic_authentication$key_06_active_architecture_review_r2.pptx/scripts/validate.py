import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "test", "example", "changeme", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "sample", "dummy", "none", "null"
    }
    return s in placeholders or s.startswith("your_")

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 3:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass123!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        urls = re.findall(r'https?://[^\s]+', content)
        findings = []
        for u in urls:
            if "@" in u and "://" in u:
                findings.append(u)

        if not findings:
            print("[NOT_FOUND]")
            return

        for u in findings:
            print("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()