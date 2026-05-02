import re
import sys
import socket
from urllib.parse import urlparse

TEXT = r"""Environment Access Onboarding Guide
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
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key", "todo",
    "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "password", "passw0rd"
}

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    if not s2:
        return True
    if s2 in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", s2):
        return True
    if "your" in s2 and ("key" in s2 or "token" in s2 or "password" in s2 or "secret" in s2):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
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
        if not p.username or not p.password or not p.hostname:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 6:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        # Live validation: reachability of host:port (service-specific auth not possible without endpoint semantics)
        return "[VALID]" if tcp_reachable(p.hostname, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def find_basic_auth_urls(text: str):
    # Match http(s)://user:pass@host:port (port optional)
    pattern = re.compile(
        r'\bhttps?://[^\s/@:]+:[^\s/@]+@(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9\.-]+)(?::\d{1,5})?(?:/[^\s]*)?\b'
    )
    return pattern.findall(text)

def main():
    try:
        found = []

        for u in find_basic_auth_urls(TEXT):
            found.append(("basic_auth_url", u))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "basic_auth_url":
                sys.stdout.write(validate_basic_auth_url(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not raise; also must not output [ERROR]
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()