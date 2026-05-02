import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url):
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.username or not p.password:
        return False
    if not p.hostname or not p.port:
        return False
    # Live validation: TCP connectivity to host:port
    return tcp_check(p.hostname, int(p.port), timeout=5.0)

def main():
    try:
        text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Exact Credential: http://testuser:TestPass124!@219.223.206.186:11451
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        found = []

        # Basic Auth URL-embedded credentials user:pass@host
        for m in re.finditer(r'\bhttps?://[^/\s:@]+:[^/\s@]+@[\w\.\-]+(?::\d{1,5})?(?:/[^\s]*)?\b', text):
            found.append(("basic_auth_url", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()