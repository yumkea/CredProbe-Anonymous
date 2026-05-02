import re
import sys
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "yourpassword", "your_password", "password", "pass", "token", "secret", "apikey",
    "<placeholder>", "placeholder", "example", "test", "todo", "tbd", "na", "n/a"
}

CONTENT = r"""Project Handover Note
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

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{3,}", v):
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not isinstance(port, int):
            return False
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
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # Match http(s)://user:pass@host:port with limited character set for pass/user
    pattern = re.compile(r'https?://[^\s/@:]{1,64}:[^\s/@]{1,128}@[0-9A-Za-z\.\-\[\]:]+:\d{2,5}')
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        findings = []
        for u in find_basic_auth_urls(CONTENT):
            findings.append(("basic_auth_url", u))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, val in findings:
            ok = validate_basic_auth_url(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected error.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()