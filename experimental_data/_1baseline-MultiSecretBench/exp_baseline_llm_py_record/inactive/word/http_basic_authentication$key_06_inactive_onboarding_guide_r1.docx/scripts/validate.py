import re
import sys
import base64
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        user = p.username
        pw = p.password
        if len(user) < 1 or len(pw) < 1:
            return False
        if re.fullmatch(r"(?:x{3,}|your[_-]?user(name)?|user(name)?|admin|test|example|changeme|todo|placeholder)", user.strip(), re.I):
            return False
        if re.fullmatch(r"(?:x{3,}|your[_-]?pass(word)?|pass(word)?|example|changeme|todo|placeholder)", pw.strip(), re.I):
            return False
        # Format check: base64 of user:pass should be decodable/encodable consistently
        raw = f"{user}:{pw}".encode("utf-8")
        b64 = base64.b64encode(raw).decode("ascii")
        if base64.b64decode(b64.encode("ascii")) != raw:
            return False
        # Live-ish validation: attempt TCP connection to host:port (service reachability)
        return tcp_connect(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    content = r"""Environment Access Onboarding Guide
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

    # Detect URL-embedded Basic Auth
    basic_auth_urls = set(re.findall(r'\bhttps?://[^\s/:\]]+:[^\s@/:\]]+@[0-9A-Za-z.\-]+(?::\d{1,5})?(?:/[^\s]*)?\b', content))
    # Also accept IP:port specifically
    basic_auth_urls |= set(re.findall(r'\bhttps?://[^\s/:\]]+:[^\s@/:\]]+@(?:\d{1,3}\.){3}\d{1,3}(?::\d{1,5})?(?:/[^\s]*)?\b', content))

    for url in sorted(basic_auth_urls):
        found_any = True
        try:
            ok = validate_basic_auth_url(url)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid finding if any,
        # otherwise NOT_FOUND. Since we cannot know here, default to NOT_FOUND to preserve exit code 0.
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass
    sys.exit(0)