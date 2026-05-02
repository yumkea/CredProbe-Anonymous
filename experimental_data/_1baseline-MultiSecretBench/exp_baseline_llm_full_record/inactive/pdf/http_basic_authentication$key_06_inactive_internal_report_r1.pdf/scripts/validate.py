import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "password", "pass", "test", "example", "todo"}:
        return True
    if "your_" in v or "placeholder" in v or "<" in v or ">" in v:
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
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 8:
            return False
        # Live check: TCP connectivity only (no credential disclosure)
        with socket.create_connection((p.hostname, int(p.port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    text = r"""Internal Incident Review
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
    findings = []

    # Basic-auth URL detection (user:pass@host:port)
    url_pat = re.compile(r'\bhttps?://[^\s/]+:[^\s/]+@[A-Za-z0-9\.\-]+(?::\d{2,5})?\b')
    for m in url_pat.finditer(text):
        url = m.group(0)
        p = urlparse(url)
        if p.username is not None and p.password is not None and p.hostname and p.port:
            findings.append(("basic_auth_url", url))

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
    main()