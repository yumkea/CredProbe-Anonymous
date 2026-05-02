import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "your_api_key_here",
        "todo", "tbd", "xxx", "example", "sample", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<placeholder>", "{placeholder}", "[placeholder]"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if not p.port:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 6:
            return "[INVALID]"

        # Live validation: TCP connect reachability to host:port (no credential verification possible without app endpoint)
        try:
            with socket.create_connection((p.hostname, int(p.port)), timeout=5):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    content = r"""Internal Incident Review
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

    m = re.search(r'Exact Credential:\s*(https?://[^\s]+)', content)
    if m:
        cred = m.group(1).strip()
        found.append(("basic_auth_url", cred))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        if typ == "basic_auth_url":
            print(validate_basic_auth_url(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")