import re
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "passwd"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        if p.port is not None and not (1 <= p.port <= 65535):
            return "[INVALID]"
        return "[VALID]"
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
        pattern = re.compile(r'https?://[^\s:@/]+:[^\s@/]+@[^\s/]+')
        found = pattern.findall(text)

        if not found:
            print("[NOT_FOUND]")
            return

        for cred in found:
            print(validate_basic_auth_url(cred))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()