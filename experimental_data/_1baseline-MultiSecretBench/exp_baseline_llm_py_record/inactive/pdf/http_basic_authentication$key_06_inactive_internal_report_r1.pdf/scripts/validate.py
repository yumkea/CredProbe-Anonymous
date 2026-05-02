import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> str:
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
        # Live validation: TCP connectivity check to host:port (service reachability).
        # We do not send credentials over the wire here.
        with socket.create_connection((p.hostname, int(p.port)), timeout=timeout):
            pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    text = (
        "Internal Incident Review\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
        "while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: HTTP Basic Auth URL\n"
        "Status Label: inactive\n"
        "Exact Credential: http://testuser:TestPass124!@219.223.206.186:11451\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
        "the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
        "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
        "appearing in isolation.\n"
    )

    # Detect HTTP Basic Auth URL with user:pass@
    m = re.search(r'\bhttps?://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+\b', text)
    if m:
        basic_url = m.group(0)
        findings.append(("basic_auth_url", basic_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "basic_auth_url":
            print(validate_basic_auth_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result.
        print("[INVALID]")