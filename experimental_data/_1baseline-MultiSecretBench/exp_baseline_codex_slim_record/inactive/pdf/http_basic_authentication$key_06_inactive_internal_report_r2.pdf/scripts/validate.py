import re
from urllib.parse import urlparse
import socket

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "null", "none", "password", "secret"
    }
    return s in placeholders or s.startswith("your_")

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
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        try:
            sock = socket.create_connection((p.hostname, port), timeout=5)
            sock.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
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
appearing in isolation."""
        findings = []
        pattern = r'https?://[^\s:@/]+:[^\s@/]+@[^\s/]+'
        for m in re.finditer(pattern, text):
            findings.append(m.group(0))

        if not findings:
            print("[NOT_FOUND]")
            return

        for f in findings:
            print(validate_basic_auth_url(f))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()