import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_password", "your_pass", "your_user", "your_username",
        "your_key", "your_api_key", "yourapikey", "your_token", "todo", "tbd", "xxx", "xxxx",
        "<placeholder>", "placeholder", "example", "test_token", "testkey"
    ]
    if v in placeholders:
        return True
    if "your_" in v or v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname or p.port is None:
        return False
    if p.username is None or p.password is None:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    if len(p.password) < 6:
        return False
    try:
        with socket.create_connection((p.hostname, int(p.port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

    text = """Service Configuration Manual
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

    m = re.search(r'Exact Credential:\s*(\S+)', text)
    if m:
        cred = m.group(1).strip()
        findings.append(("http_basic_auth_url", cred))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, value in findings:
        try:
            ok = validate_basic_auth_url(value, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")