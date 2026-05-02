import re
import sys
from urllib.parse import urlparse

DSN = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    if not s2:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "test", "dummy", "sample"
    ]
    if s2 in placeholders:
        return True
    for p in placeholders:
        if p in s2:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username):
            return False
        host = u.hostname or ""
        if not host:
            return False
        if "ingest" not in host or "sentry.io" not in host:
            return False
        if not re.search(r"^o\d+", host):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False
    try:
        # Only embedded credential is a Sentry DSN
        if DSN and DSN.strip():
            found_any = True
            ok = validate_sentry_dsn(DSN)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid for this found item if any
        if found_any:
            sys.stdout.write("[INVALID]\n")
        else:
            sys.stdout.write("[NOT_FOUND]\n")
        return

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    main()