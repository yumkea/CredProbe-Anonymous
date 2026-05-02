import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "example", "test", "todo", "xxx", "<placeholder>", "placeholder"
    ]
    if any(p in v for p in placeholders):
        return True
    if v in {"password", "pass", "secret", "token", "key"}:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        user = p.username
        pwd = p.password
        if not user or pwd is None or pwd == "":
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        # Live validation: service reachability (TCP) to host:port
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    content = """Architecture Review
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

    # Extract HTTP Basic Auth URL with embedded user:pass@
    for m in re.finditer(r'\bhttps?://[^\s/@]+:[^\s/@]+@[^\s/]+(?::\d{1,5})?\b', content):
        found.append(m.group(0))

    if not found:
        print("[NOT_FOUND]")
        return

    for item in found:
        try:
            ok = validate_basic_auth_url(item)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for safety and exit 0
        print("[INVALID]")