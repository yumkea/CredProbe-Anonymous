import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>",
        "example", "test", "password", "secret", "token"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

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
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            s.close()
            return "[VALID]"
        except Exception:
            try:
                s.close()
            except Exception:
                pass
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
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
appearing in isolation."""
        pattern = r'https?://[^\s:@/]+:[^\s@/]+@[^\s:/]+(?::\d{1,5})?'
        found = re.findall(pattern, text)
        if not found:
            print("[NOT_FOUND]")
            return
        for cred in found:
            print(validate_basic_auth_url(cred))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()