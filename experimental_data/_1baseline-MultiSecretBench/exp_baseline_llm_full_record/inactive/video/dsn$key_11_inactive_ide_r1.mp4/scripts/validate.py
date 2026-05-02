import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "dummy", "test", "xxx", "xxxx",
        "<placeholder>", "{placeholder}", "placeholder"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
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
        # key is typically 32 hex chars, but allow 16-64 hex to be lenient
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", u.username):
            return False
        if not u.hostname:
            return False
        # Sentry DSN usually ends with sentry.io, but accept custom domains; must contain 'sentry'
        if "sentry" not in u.hostname.lower():
            return False
        # project id in path
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        # Extracted DSNs from provided file content (hardcoded, no file I/O)
        dsns = [
            "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecedd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
        ]

        found_any = False
        for dsn in dsns:
            found_any = True
            ok = validate_sentry_dsn(dsn)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; print INVALID on any internal error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()