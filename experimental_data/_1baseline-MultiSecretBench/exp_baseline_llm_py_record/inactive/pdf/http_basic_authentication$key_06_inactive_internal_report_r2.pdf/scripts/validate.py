import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s):
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "yourtokenhere", "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder",
        "example", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_basic_auth_url(url):
    try:
        if not isinstance(url, str) or not url:
            return False
        if is_placeholder(url):
            return False
        pu = urlparse(url)
        if pu.scheme not in ("http", "https"):
            return False
        if not pu.hostname:
            return False
        if pu.username is None or pu.password is None:
            return False
        if is_placeholder(pu.username) or is_placeholder(pu.password):
            return False
        if len(pu.username) < 1 or len(pu.password) < 4:
            return False
        port = pu.port
        if port is None:
            port = 443 if pu.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        # Live check: TCP connect only (safe)
        return tcp_check(pu.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def extract_basic_auth_urls(text):
    # Prefer strict matching to reduce false positives: scheme://user:pass@host:port
    pat = re.compile(r'\bhttps?://[^\s/:@]+:[^\s/@]+@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9\.\-]+)(?::\d{1,5})?(?:/[^\s]*)?\b')
    return list(dict.fromkeys(pat.findall(text)))

def main():
    try:
        file_text = """Internal Incident Review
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
        found = []
        found.extend(extract_basic_auth_urls(file_text))

        if not found:
            print("[NOT_FOUND]")
            return

        for url in found:
            ok = validate_basic_auth_url(url)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid for one detected item, else not found.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()