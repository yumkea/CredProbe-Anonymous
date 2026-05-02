import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    u = urlparse(dsn.strip().strip('"').strip("'"))
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if not u.hostname.endswith(".ingest.sentry.io") and ".ingest." not in u.hostname:
        return False
    if not u.username:
        return False
    if not re.fullmatch(r"[a-fA-F0-9]{32}", u.username):
        return False
    path = (u.path or "").strip("/")
    if not re.fullmatch(r"\d{6,}", path):
        return False
    if not re.search(r"\.sentry\.io$", u.hostname) and "sentry.io" not in u.hostname:
        return False
    return True

def main():
    found_any = False
    outputs = []

    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect Sentry DSN
    if isinstance(leaked_secret, str) and leaked_secret.strip():
        found_any = True
        try:
            outputs.append("[VALID]" if validate_sentry_dsn(leaked_secret) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for the single detected item or NOT_FOUND if none.
        # Since detection is static here, treat as INVALID.
        print("[INVALID]")