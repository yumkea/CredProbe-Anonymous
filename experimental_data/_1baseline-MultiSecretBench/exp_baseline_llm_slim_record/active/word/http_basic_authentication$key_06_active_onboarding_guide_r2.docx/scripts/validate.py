import re
import sys
import socket
from urllib.parse import urlparse

CONTENT = r"""Environment Access Onboarding Guide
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "placeholder", "<placeholder>", "example", "test", "xxx", "xxxx", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if not p.username or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 3:
            return False
        return tcp_reachable(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # Match http(s)://user:pass@host:port with minimal false positives (no spaces, has port)
    pattern = re.compile(r"\bhttps?://[^\s/:@]{1,64}:[^\s@]{1,128}@[A-Za-z0-9\.\-]+:\d{2,5}\b")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        findings = []

        for url in find_basic_auth_urls(CONTENT):
            findings.append(("basic_auth_url", url))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; output INVALID and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()