import re
from urllib.parse import urlparse
import socket

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        placeholders = {"xxx", "test", "example", "changeme", "your_key_here", "todo", "<placeholder>"}
        if p.username.strip().lower() in placeholders or p.password.strip().lower() in placeholders:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        try:
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def main():
    try:
        text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: active
Exact Credential: http://testuser:TestPass123!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        pattern = re.compile(r'https?://[^\s]+:[^\s]+@[^\s]+')
        matches = pattern.findall(text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            ok = validate_basic_auth_url(m.strip().rstrip('.,;'))
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()