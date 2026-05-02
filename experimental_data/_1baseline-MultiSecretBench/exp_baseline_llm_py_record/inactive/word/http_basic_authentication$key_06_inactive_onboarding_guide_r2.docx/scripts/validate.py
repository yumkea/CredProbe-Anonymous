import base64
import re
import socket
from urllib.parse import urlparse

TIMEOUT = 5.0

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "example", "sample", "demo", "test", "todo", "xxx", "<placeholder>", "placeholder"
    ]
    return any(p in v for p in placeholders)

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False

        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        with socket.create_connection((host, port), timeout=TIMEOUT):
            return True
    except Exception:
        return False

def main():
    found = []

    text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Exact Credential: http://testuser:TestPass124!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    m = re.search(r'Exact Credential:\s*(https?://[^\s]+)', text)
    if m:
        cred = m.group(1).strip()
        found.append(("basic_auth_url", cred))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "basic_auth_url":
                ok = validate_basic_auth_url(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")