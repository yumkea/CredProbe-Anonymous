import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "your-", "yourkey", "your_key", "yourpassword",
        "example", "sample", "testtoken", "test_token", "testkey", "test_key", "todo",
        "<placeholder>", "placeholder", "xxx", "xxxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 32:
            return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        if is_placeholder(parsed.username) or is_placeholder(parsed.password):
            return False
        if len(parsed.password) < 8:
            return False
        port = parsed.port
        if port is None:
            port = 443 if parsed.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False

        with socket.create_connection((parsed.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    text = """Internal Incident Review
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
    found = []

    # Detect URL-embedded basic auth credentials
    url_pat = re.compile(r'\bhttps?://[^\s/]+:[^\s/]+@[^\s/:]+(?::\d{1,5})?(?:/[^\s]*)?\b')
    for m in url_pat.finditer(text):
        candidate = m.group(0).rstrip(").,;\"'")
        found.append(("basic_auth_url", candidate))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "basic_auth_url":
            ok = validate_basic_auth_url(value, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if anything goes wrong.
        print("[INVALID]")