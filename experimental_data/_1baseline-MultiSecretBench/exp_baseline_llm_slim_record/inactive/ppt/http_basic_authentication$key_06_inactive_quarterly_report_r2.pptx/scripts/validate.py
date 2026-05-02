import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder",
        "xxxxx", "xxx", "testtest", "password", "pass", "secret", "token"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.username or not p.password:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        ok = tcp_check(p.hostname, int(port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    text = """Quarterly Report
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

    # Detect URL-embedded basic auth
    m = re.search(r'\bhttps?://[^/\s:@]+:[^/\s@]+@[^/\s]+\b', text)
    if m:
        found.append(("basic_auth_url", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "basic_auth_url":
            print(validate_basic_auth_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")