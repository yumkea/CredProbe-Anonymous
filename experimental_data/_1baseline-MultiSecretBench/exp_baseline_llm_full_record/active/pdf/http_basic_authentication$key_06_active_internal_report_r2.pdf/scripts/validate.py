import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_password", "your_pass", "your_token",
        "your_api_key", "yourapikey", "your_api_key_here", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 20:
            return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if not p.username or not p.password:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False

        # Live validation per constraints: TCP connectivity check
        with socket.create_connection((p.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def extract_basic_auth_urls(text: str):
    pattern = re.compile(r'\bhttps?://[^\s<>"\']+:[^\s<>"\']+@[A-Za-z0-9\.\-]+(?::\d{1,5})?(?:/[^\s<>"\']*)?\b')
    candidates = pattern.findall(text)
    # Prefer under-reporting: only keep those that parse as basic-auth URLs
    results = []
    for c in candidates:
        try:
            p = urlparse(c)
            if p.username is not None and p.password is not None and p.hostname:
                results.append(c)
        except Exception:
            continue
    return results

FILE_TEXT = """Internal Incident Review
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

def main():
    findings = []

    # Extract and validate Basic Auth URL
    for url in extract_basic_auth_urls(FILE_TEXT):
        findings.append(("basic_auth_url", url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value, timeout=5.0)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, emit a conservative INVALID line
        print("[INVALID]")