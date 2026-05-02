import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test"
    ]
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        if not u.hostname:
            return False
        if "ingest" not in u.hostname or "sentry.io" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect Sentry DSN
    if "ingest" in leaked_secret and "sentry.io" in leaked_secret and "@" in leaked_secret:
        found.append(("sentry_dsn", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID instead
        sys.stdout.write("[INVALID]\n")