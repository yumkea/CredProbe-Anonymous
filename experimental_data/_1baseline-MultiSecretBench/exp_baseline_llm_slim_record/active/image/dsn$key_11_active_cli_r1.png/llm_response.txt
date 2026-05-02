import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "sample", "test", "dummy", "null", "none"
    ]
    if low in placeholders:
        return True
    if any(p in low for p in ["your_", "replace_me", "set_me", "insert_", "put_", "enter_"]) and len(low) <= 64:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or "sentry.io" not in u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        host = u.hostname.lower()
        if "ingest" not in host:
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    # Extracted from provided file content (hardcoded; no file I/O)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect Sentry DSN
    if validate_sentry_dsn(sentry_dsn):
        found.append(True)
    else:
        found.append(False)

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in found:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark invalid for this run
        sys.stdout.write("[INVALID]\n")