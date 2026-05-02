import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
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
        if not u.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", u.username):
            return False
        if not u.hostname:
            return False
        if "sentry" not in u.hostname.lower():
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{3,20}", path):
            return False
        if not u.hostname.lower().endswith("sentry.io"):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False

        # Extracted from provided file content
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

        if leaked_secret:
            found_any = True
            if validate_sentry_dsn(leaked_secret):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")

    except Exception:
        # Must not crash; mark as invalid on unexpected issues
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)