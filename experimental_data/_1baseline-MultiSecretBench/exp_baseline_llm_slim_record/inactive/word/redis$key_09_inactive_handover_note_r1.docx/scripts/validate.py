import re
import socket
from urllib.parse import urlparse

FILE_TEXT = r"""Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Redis Connection String
Status Label: inactive
Exact Credential: redis://:TestPass124!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "your-token-here", "your_token_here", "placeholder", "<placeholder>", "example",
    "test", "testing", "todo", "tbd", "xxx", "xxxx", "redacted", "dummy", "sample"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    for ph in PLACEHOLDERS:
        if ph in low and len(low) <= 32:
            return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_connstr(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        # Password may be empty in some cases, but here ensure not placeholder if present
        if u.password is not None and is_placeholder(u.password):
            return False
        # Live check: TCP connectivity only (redis lib might not support TLS etc. reliably here)
        return tcp_reachable(u.hostname, u.port, timeout=5.0)
    except Exception:
        return False

def find_redis_connstrings(text: str):
    # Conservative: match explicit redis/rediss URLs with no whitespace
    pat = re.compile(r'\bredis(?:s)?://[^\s<>"\']+')
    vals = []
    for m in pat.finditer(text):
        v = m.group(0).strip().rstrip(").,;")
        vals.append(v)
    # De-dup preserve order
    seen = set()
    out = []
    for v in vals:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out

def main():
    found_any = False
    outputs = []

    redis_urls = find_redis_connstrings(FILE_TEXT)
    for url in redis_urls:
        found_any = True
        try:
            if validate_redis_connstr(url):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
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
        # otherwise NOT_FOUND.
        try:
            if find_redis_connstrings(FILE_TEXT):
                print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            print("[NOT_FOUND]")