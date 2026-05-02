import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_api_key", "your_password",
        "your_key_here", "your_token", "todo", "tbd", "example", "test", "sample",
        "<placeholder>", "placeholder", "xxxx", "xxx", "password", "pass", "secret"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "replace_me", "redacted"]):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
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
        # Live validation: connectivity check to host:port
        if tcp_connect(p.hostname, int(p.port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []

    # Basic Auth URL with user:pass@
    for m in re.finditer(r'\bhttps?://[^\s/@:]+:[^\s/@]+@[\w\.\-]+(?::\d{1,5})?(?:/[^\s]*)?', text):
        found.append(("basic_auth_url", m.group(0)))

    return found

def main():
    try:
        content = """Project Handover Note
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
        secrets = extract_secrets(content)

        if not secrets:
            print("[NOT_FOUND]")
            return

        for typ, val in secrets:
            if typ == "basic_auth_url":
                print(validate_basic_auth_url(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()