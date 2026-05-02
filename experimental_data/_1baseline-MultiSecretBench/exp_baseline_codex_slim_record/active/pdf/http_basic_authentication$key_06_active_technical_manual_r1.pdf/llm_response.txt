import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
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
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        try:
            s = socket.create_connection((p.hostname, port), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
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
appearing in isolation."""
        pattern = re.compile(r'https?://[^\s]+:[^\s]+@[^\s]+')
        found = pattern.findall(content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                print(validate_basic_auth_url(item))
    except Exception:
        print("[INVALID]")