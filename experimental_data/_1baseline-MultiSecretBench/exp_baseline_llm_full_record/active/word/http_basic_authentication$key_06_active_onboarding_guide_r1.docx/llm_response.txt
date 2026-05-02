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
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "example", "sample", "test", "dummy", "<placeholder>", "placeholder",
    "xxx", "xxxx", "password", "pass", "secret", "token", "apikey"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*_\-\.]{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        m = re.search(r'Exact Credential:\s*(https?://[^\s]+)', CONTENT)
        if m:
            cred = m.group(1).strip()
            ok = validate_basic_auth_url(cred)
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)