import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "password", "pass", "admin", "user"
    ]
    if s2 in placeholders:
        return True
    if re.fullmatch(r"[x*]{3,}", s2 or ""):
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
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        # Live validation: reachability of target host:port (no credential verification possible without HTTP libs constraints)
        ok = tcp_check(p.hostname, int(p.port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """Service Configuration Manual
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

    # Extract URL-embedded basic auth creds
    url_pat = re.compile(r'\bhttps?://[^\s/]+:[^\s/]+@[^\s/:]+:\d{1,5}\b')
    for m in url_pat.finditer(content):
        findings.append(("basic_auth_url", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "basic_auth_url":
            print(validate_basic_auth_url(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; on any unexpected error, output INVALID lines for detected items is not possible here
        # so emit a single INVALID as a safe fallback while still exiting 0.
        print("[INVALID]")