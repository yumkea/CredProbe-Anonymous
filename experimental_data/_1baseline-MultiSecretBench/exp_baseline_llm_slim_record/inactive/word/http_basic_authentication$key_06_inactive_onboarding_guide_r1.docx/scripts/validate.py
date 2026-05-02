import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "example", "sample",
        "placeholder", "<placeholder>", "xxx", "xxxx", "testtest", "password"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_password", "your_pass", "your_user", "your_key", "your_token", "your_secret"]):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        port = p.port or (443 if p.scheme == "https" else 80)
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False

        # Basic auth token format sanity
        token = base64.b64encode(f"{p.username}:{p.password}".encode("utf-8")).decode("ascii")
        try:
            base64.b64decode(token.encode("ascii"), validate=True)
        except Exception:
            return False

        # Live validation: TCP connectivity to host:port
        with socket.create_connection((p.hostname, port), timeout=timeout):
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

    # Extract HTTP Basic Auth URL
    m = re.search(r'\bhttps?://[^ \t\r\n]+:[^ \t\r\n]+@[\w\.\-]+(?::\d{1,5})?\b', text)
    if m:
        found.append(("basic_auth_url", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = False
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    main()