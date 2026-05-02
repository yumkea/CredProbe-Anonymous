import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        if not u.netloc:
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False

    # Embedded extracted value(s) from provided file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    results = []

    # Sentry DSN detection/validation
    if sentry_dsn:
        found_any = True
        try:
            results.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for r in results:
        sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on any unexpected error
        sys.stdout.write("[INVALID]\n")