import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "notset", "none", "null"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", key):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{3,20}", path):
            return False
        if "sentry.io" not in (u.hostname or ""):
            return False
        return True
    except Exception:
        return False

def main():
    found = 0
    outputs = []

    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    # Detect and validate Sentry DSN
    if leaked_secret and "sentry.io" in leaked_secret:
        found += 1
        outputs.append("[VALID]" if validate_sentry_dsn(leaked_secret) else "[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per requirement
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)