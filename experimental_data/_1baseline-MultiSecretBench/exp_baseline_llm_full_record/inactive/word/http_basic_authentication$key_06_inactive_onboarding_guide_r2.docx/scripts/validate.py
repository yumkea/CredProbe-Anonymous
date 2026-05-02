import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "xxxx", "admin", "password"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_password", "your_pass", "your_user", "your_username", "your_key", "your_token", "your_secret"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False

        # Live validation: TCP connectivity to host:port (no auth verification possible without protocol specifics)
        try:
            with socket.create_connection((p.hostname, int(p.port)), timeout=5):
                return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    findings = []

    content = """Environment Access Onboarding Guide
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

    # Detect URL-embedded Basic Auth
    for m in re.finditer(r'\bhttps?://[^\s/]+:[^\s/]+@[^\s/:]+:\d{2,5}\b', content):
        findings.append(("basic_auth_url", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")