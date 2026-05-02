import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "null", "none", "password", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    s = dsn.strip().strip('"').strip("'")
    if is_placeholder(s):
        return False
    try:
        u = urlparse(s)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        # Sentry public key typically hex, but accept broader non-empty
        if not re.fullmatch(r"[A-Za-z0-9]+", u.username):
            return False
        # Must have a numeric project id in path
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{3,}", path):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        if ".ingest." not in host and not host.startswith("ingest."):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        # Detect Sentry DSN pattern conservatively
        if re.search(r"^https?://[^/@]+@[^/]+/\d+$", leaked_secret.strip()):
            found.append(("sentry_dsn", leaked_secret))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "sentry_dsn":
                ok = validate_sentry_dsn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()