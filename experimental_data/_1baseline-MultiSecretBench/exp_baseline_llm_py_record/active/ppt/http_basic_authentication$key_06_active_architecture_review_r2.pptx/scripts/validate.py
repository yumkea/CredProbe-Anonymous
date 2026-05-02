import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_token", "your_password",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy"
    ]
    return any(p in v for p in placeholders)

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname or not p.port:
        return False
    if p.username is None or p.password is None:
        return False
    if not p.username.strip() or not p.password.strip():
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    if len(p.password) < 4:
        return False
    return tcp_reachable(p.hostname, int(p.port), timeout=5.0)

def main():
    labels = []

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

    # Extract URL-embedded basic auth
    basic_auth_urls = set()
    for m in re.finditer(r'\bhttps?://[^\s<>"\']+\b', content):
        u = m.group(0).strip().rstrip(").,;")
        pu = urlparse(u)
        if pu.username is not None and pu.password is not None and pu.hostname and pu.port:
            basic_auth_urls.add(u)

    for u in sorted(basic_auth_urls):
        try:
            labels.append("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
        return

    for lab in labels:
        print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)