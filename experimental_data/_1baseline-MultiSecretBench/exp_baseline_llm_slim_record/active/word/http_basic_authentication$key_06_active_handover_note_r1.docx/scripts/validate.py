import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "xxxx",
        "password", "pass", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "replace_me"]):
        return True
    return False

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
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if not p.username or not p.password or len(p.password) < 4:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        reachable = tcp_check(p.hostname, int(p.port), timeout=5.0)
        return "[VALID]" if reachable else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    content = r"""Project Handover Note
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
    findings = []

    # Basic auth URL (user:pass@host:port)
    url_pat = re.compile(r'\bhttps?://[^\s/]+:[^\s/]+@[A-Za-z0-9\.\-]+(?::\d{2,5})?(?:/[^\s]*)?\b')
    for m in url_pat.finditer(content):
        findings.append(("basic_auth_url", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        if typ == "basic_auth_url":
            print(validate_basic_auth_url(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")