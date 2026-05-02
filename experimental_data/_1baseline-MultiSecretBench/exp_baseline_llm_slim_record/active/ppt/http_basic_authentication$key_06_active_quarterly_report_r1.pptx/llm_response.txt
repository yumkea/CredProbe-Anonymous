import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_password", "your_pass",
        "your_token", "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "test_key", "testtoken", "fake", "dummy"
    ]
    if s2 in placeholders:
        return True
    if any(p in s2 for p in placeholders):
        # Avoid flagging legitimate "testuser" etc. too aggressively
        if s2 in ("testuser", "testpass", "password", "pass", "user", "username"):
            return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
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
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 6:
            return "[INVALID]"

        # Validate that user:pass is representable in Basic auth header
        userpass = f"{p.username}:{p.password}"
        try:
            base64.b64encode(userpass.encode("utf-8")).decode("ascii")
        except Exception:
            return "[INVALID]"

        # Live check: TCP reachability to host:port (no HTTP request required)
        if tcp_reachable(p.hostname, int(p.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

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

    # Detect URL-embedded basic auth
    # Prefer strict parse rather than broad regex to reduce false positives.
    for m in re.finditer(r'\bhttps?://[^\s<>"\']+\b', content):
        url = m.group(0).strip().rstrip(").,;")
        p = urlparse(url)
        if p.username is not None and p.password is not None:
            findings.append(("basic_auth_url", url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "basic_auth_url":
            print(validate_basic_auth_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")