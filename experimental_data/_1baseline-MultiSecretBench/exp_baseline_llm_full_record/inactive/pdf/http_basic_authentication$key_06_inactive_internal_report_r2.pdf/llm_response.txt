import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = {
        "changeme", "change_me", "changeit", "password", "pass", "passwd", "pwd",
        "yourpassword", "your_password", "your_pass", "your_passwd", "your_pwd",
        "your_key", "your_key_here", "your_api_key", "your_api_key_here",
        "your_token", "your_token_here", "token", "secret", "example", "test",
        "todo", "tbd", "na", "n/a", "null", "none", "<placeholder>", "placeholder", "xxx", "xxxx"
    }
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "example", "sample", "dummy"]):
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
        if len(p.username) == 0 or len(p.password) == 0:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        reachable = tcp_check(p.hostname, int(p.port), timeout=5.0)
        return "[VALID]" if reachable else "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_secrets_and_pii(text: str):
    findings = []

    # URL-embedded Basic Auth
    for m in re.finditer(r'\bhttps?://[^\s/]+:[^\s@/]+@[A-Za-z0-9\.\-]+(?::\d{1,5})?(?:/[^\s]*)?\b', text):
        findings.append(("basic_auth_url", m.group(0)))

    # Conservative email detection (not present here, but required)
    for m in re.finditer(r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b', text):
        findings.append(("email", m.group(0)))

    return findings

def main():
    text = """Internal Incident Review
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

    findings = detect_secrets_and_pii(text)

    # Deduplicate by (type, value)
    seen = set()
    uniq = []
    for t, v in findings:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            uniq.append((t, v))

    if not uniq:
        print("[NOT_FOUND]")
        return

    for t, v in uniq:
        try:
            if t == "basic_auth_url":
                print(validate_basic_auth_url(v))
            elif t == "email":
                # Basic format validation already satisfied by regex
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result for the single run context
        print("[INVALID]")