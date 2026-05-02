import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_api_key", "your_password",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "testtoken"
    ]
    if s2 in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s2):
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"

        # Live validation for HTTP Basic Auth URL:
        # Use TCP connectivity to host:port as a minimal "live" check without executing auth against unknown endpoint.
        # Reachable TCP = VALID, else INVALID.
        try:
            with socket.create_connection((p.hostname, int(port)), timeout=5):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []
    try:
        content = """Environment Access Onboarding Guide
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
        # Detect Basic Auth URL (user:pass@host)
        url_candidates = re.findall(r'\bhttps?://[^\s<>"]+\b', content)
        found = False
        for u in url_candidates:
            p = urlparse(u)
            if p.username is not None and p.password is not None and p.hostname:
                found = True
                outputs.append(validate_basic_auth_url(u))

        if not found:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                line = "[INVALID]"
            print(line)
    except Exception:
        # Must not crash; print INVALID for any runtime issue.
        if outputs:
            for _ in outputs:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()