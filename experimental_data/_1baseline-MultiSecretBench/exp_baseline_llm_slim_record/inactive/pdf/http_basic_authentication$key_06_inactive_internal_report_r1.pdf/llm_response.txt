import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "yourapikeyhere",
        "todo", "tbd", "example", "test", "sample", "placeholder", "xxx", "<placeholder>"
    ]
    if s_low in placeholders:
        return True
    if "your_" in s_low or "replace" in s_low:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    u = urlparse(url)
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname or not u.port:
        return False
    if u.username is None or u.password is None:
        return False
    if len(u.username) == 0 or len(u.password) == 0:
        return False
    if is_placeholder(u.username) or is_placeholder(u.password):
        return False
    # live check: TCP connect to host:port
    try:
        with socket.create_connection((u.hostname, int(u.port)), timeout=5):
            return True
    except Exception:
        return False

def extract_candidates(text: str):
    cands = []
    # URL-embedded basic auth
    for m in re.finditer(r'https?://[^\s<>"\')]+', text):
        url = m.group(0).rstrip('.,;')
        if "@" in url and "://" in url:
            cands.append(("basic_auth_url", url))
    return cands

def main():
    text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Exact Credential: http://testuser:TestPass124!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
    found_any = False
    for kind, value in extract_candidates(text):
        found_any = True
        ok = False
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding absence is not possible here, but keep exit code 0.
        print("[NOT_FOUND]")