import re
import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if not p.username or not p.password:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if p.username.lower() in {"test", "user", "username", "yourusername"}:
            return False
        if p.password.lower() in {"password", "pass", "changeme", "changeit", "example", "test", "yourpassword"}:
            return False

        # Live validation (service reachability): attempt TCP connect to host:port
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, int(p.port)))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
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
        # Extract URL-embedded Basic Auth
        urls = re.findall(r'http[s]?://[^\s<>"\']+', content)
        candidates = []
        for u in urls:
            if re.search(r'://[^/\s]+:[^@/\s]+@', u):
                candidates.append(u)

        if not candidates:
            print("[NOT_FOUND]")
            return

        for u in candidates:
            ok = validate_basic_auth_url(u)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; emit INVALID for the item(s) implied.
        print("[INVALID]")

if __name__ == "__main__":
    main()