import re
import sys
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>",
        "replace_me", "replace-me", "placeholder"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 64:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    if len(dsn) < 20:
        return False
    u = urlparse(dsn.strip().strip('"').strip("'"))
    if u.scheme not in ("http", "https"):
        return False
    if not u.username:
        return False
    key = u.username.strip()
    if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        return False
    host = (u.hostname or "").lower()
    if "sentry.io" not in host:
        return False
    path = (u.path or "").strip("/")
    if not re.fullmatch(r"\d+", path):
        return False
    return True

def main():
    try:
        found_any = False
        results = []

        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        if leaked_secret:
            found_any = True
            results.append("[VALID]" if validate_sentry_dsn(leaked_secret) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)