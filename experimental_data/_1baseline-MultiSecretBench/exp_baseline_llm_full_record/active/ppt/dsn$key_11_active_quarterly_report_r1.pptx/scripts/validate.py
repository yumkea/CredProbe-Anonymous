import re
import sys
import json
import base64
from urllib.parse import urlparse

FILE_TEXT = """Quarterly Report
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", u.username or ""):
            return False
        host = u.hostname or ""
        if not host:
            return False
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text: str):
    pattern = re.compile(r"https?://[^\s'\"<>]+@[^/\s'\"<>]+/\d+")
    dsns = []
    for m in pattern.finditer(text):
        dsns.append(m.group(0))
    # De-dup preserve order
    seen = set()
    out = []
    for d in dsns:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out

def main():
    try:
        found_any = False
        dsns = find_sentry_dsns(FILE_TEXT)
        for dsn in dsns:
            found_any = True
            ok = validate_sentry_dsn(dsn)
            print("[VALID]" if ok else "[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding if anything was being processed, else not found
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)