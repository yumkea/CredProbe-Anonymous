import re
import sys
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "replace_me", "replace-me", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or "ingest" not in u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect Sentry DSN
    if re.search(r"https?://[^@\s]+@[^/\s]+/\d+", leaked_secret):
        found.append(("sentry_dsn", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        try:
            if typ == "sentry_dsn":
                ok = validate_sentry_dsn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass