import re
import base64
import socket
from urllib.parse import urlparse

FILE_TEXT = r"""Environment Access Onboarding Guide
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_username", "your_user",
    "your_key", "your_api_key", "your_api_key_here", "your_token", "your_token_here",
    "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and len(v) <= 64:
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.username) < 1 or len(p.password) < 1:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"

        # Live validation: TCP connect to host:port with timeout.
        # Reachable socket implies "usable endpoint" for this credential artifact.
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(5.0)
            s.connect((p.hostname, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def find_basic_auth_urls(text: str):
    # Prefer strict URL with user:pass@host[:port]
    candidates = set()
    for m in re.finditer(r'\bhttps?://[^\s<>"\']+\b', text):
        u = m.group(0).strip().rstrip(").,;")
        try:
            p = urlparse(u)
            if p.username is not None and p.password is not None and p.hostname:
                candidates.add(u)
        except Exception:
            continue
    return list(candidates)

def main():
    try:
        found = []

        # Detect HTTP Basic Auth URL (URL-embedded user:pass)
        for u in find_basic_auth_urls(FILE_TEXT):
            found.append(("basic_auth_url", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "basic_auth_url":
                print(validate_basic_auth_url(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected issue.
        print("[INVALID]")

if __name__ == "__main__":
    main()