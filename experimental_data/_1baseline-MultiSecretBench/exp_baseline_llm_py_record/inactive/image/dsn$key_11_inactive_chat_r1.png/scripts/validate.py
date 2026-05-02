import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxxxxx", "<placeholder>", "placeholder",
        "example", "sample", "test", "dummy", "replace_me", "replace-me",
        "insert", "put_your", "put-your"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "changeme", "<", ">", "example", "sample"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if is_placeholder(u.username):
            return False
        if not re.fullmatch(r"[a-f0-9]{16,64}", u.username, re.IGNORECASE):
            return False
        host = u.hostname or ""
        if "sentry" not in host.lower():
            return False
        path = (u.path or "").strip("/")
        if not path:
            return False
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    labels = []

    # Extracted from file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    # Detect and validate Sentry DSN
    if "sentry" in sentry_dsn.lower() and re.match(r"^https?://", sentry_dsn.strip()):
        labels.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        print("[INVALID]")
        sys.exit(0)