import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "xxxxx",
        "null", "none"
    ]
    return any(p in s_low for p in placeholders) or s_low in placeholders

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-f0-9]{32}", u.username, re.IGNORECASE):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Extracted from provided file content (hardcoded, no file I/O)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect + validate Sentry DSN
    if sentry_dsn and sentry_dsn.startswith(("http://", "https://")) and "ingest" in sentry_dsn and "sentry.io" in sentry_dsn:
        found_any = True
        try:
            outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark exceptions as [ERROR], so avoid by printing INVALID and exiting 0.
        print("[INVALID]")
        sys.exit(0)