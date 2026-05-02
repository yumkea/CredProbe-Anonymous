import re
import sys
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    v2 = v.strip().lower()
    if not v2:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy", "redacted"
    ]
    if v2 in placeholders:
        return True
    for p in placeholders:
        if p in v2 and len(v2) <= 40:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in u.hostname.lower():
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False
        outputs = []

        sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        if sentry_dsn and sentry_dsn.strip():
            found_any = True
            outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()