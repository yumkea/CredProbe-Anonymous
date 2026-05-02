import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "x", "xx", "xxx", "changeme", "change_me", "todo", "tbd", "na", "n/a"}:
        return True
    bad_subs = ["your_", "example", "placeholder", "<", ">", "dummy", "sample", "test_key"]
    return any(s in v for s in bad_subs)

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        if not url or is_placeholder(url):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.port is None:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        return "[VALID]" if tcp_check(p.hostname, int(p.port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = r"""Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: active
Exact Credential: http://testuser:TestPass123!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        candidates = []
        for m in re.finditer(r'\bhttps?://[^\s<>"\']+', text):
            u = m.group(0).rstrip(").,;]")
            candidates.append(u)

        found = []
        for u in candidates:
            p = urlparse(u)
            if p.username is not None and p.password is not None and p.hostname and p.port is not None:
                found.append(u)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for u in found:
            sys.stdout.write(validate_basic_auth_url(u) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()