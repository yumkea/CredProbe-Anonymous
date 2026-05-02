import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxx", "redacted"
    ]
    if s2 in placeholders:
        return True
    if any(p in s2 for p in ["your_", "your-", "example", "placeholder", "changeme", "todo"]):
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
        if not p.hostname or p.port is None:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if not p.username or not p.password:
            return "[INVALID]"
        if len(p.password) < 4 or is_placeholder(p.password) or is_placeholder(p.username):
            return "[INVALID]"
        # Live validation: TCP connectivity to host:port (service type unknown).
        if tcp_check(p.hostname, int(p.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: active
Exact Credential: http://testuser:TestPass123!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    # Detect URL-embedded basic auth credentials.
    url_basic_auth_re = re.compile(r'\bhttps?://[^\s/@:]+:[^\s/@]+@[A-Za-z0-9\.\-\[\]:]+(?::\d{2,5})?(?:/[^\s]*)?\b')
    for m in url_basic_auth_re.finditer(content):
        url = m.group(0)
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
        # Must not output [ERROR]; also must exit 0.
        print("[INVALID]")