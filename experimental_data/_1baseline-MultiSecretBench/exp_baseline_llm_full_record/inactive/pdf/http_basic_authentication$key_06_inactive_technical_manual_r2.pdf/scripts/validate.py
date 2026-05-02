import re
import socket
from urllib.parse import urlparse

FILE_TEXT = r"""Service Configuration Manual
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

TIMEOUT = 5.0

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api|access)?[_-]?key[_-]?here|change(?:me|this)|todo|tbd|placeholder|example|test|sample|dummy|null|none|na|n/?a|password)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s = (s or "").strip()
    return bool(PLACEHOLDER_RE.match(s))

def tcp_reachable(host: str, port: int, timeout: float = TIMEOUT) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        # "Live" check: confirm endpoint is reachable over TCP
        return tcp_reachable(p.hostname, int(p.port), TIMEOUT)
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # Detect http(s) URLs containing user:pass@
    candidates = set()
    for m in re.finditer(r"\bhttps?://[^\s<>'\"()]+", text):
        u = m.group(0).rstrip(".,;:)]}<>\"'")
        if "@" in u and "://" in u:
            candidates.add(u)
    # Also detect the explicit "Exact Credential:" line
    for m in re.finditer(r"Exact Credential:\s*(https?://\S+)", text):
        u = m.group(1).strip().rstrip(".,;:)]}<>\"'")
        candidates.add(u)
    # Filter to those with userinfo
    out = []
    for u in candidates:
        try:
            p = urlparse(u)
            if p.username is not None and p.password is not None and p.hostname and p.port is not None:
                out.append(u)
        except Exception:
            continue
    return out

def main():
    try:
        findings = []

        for url in find_basic_auth_urls(FILE_TEXT):
            ok = validate_basic_auth_url(url)
            findings.append(ok)

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid finding if any, else not found
        try:
            # Conservative: if we can't determine, but there likely was a secret in text, output INVALID once.
            if "http://" in FILE_TEXT or "https://" in FILE_TEXT:
                print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()