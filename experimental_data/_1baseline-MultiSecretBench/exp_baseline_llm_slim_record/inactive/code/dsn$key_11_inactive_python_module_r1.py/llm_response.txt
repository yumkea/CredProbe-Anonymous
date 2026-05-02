import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s_low = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "dummy", "test"
    ]
    if not s_low:
        return True
    if any(p in s_low for p in placeholders):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    if not isinstance(dsn, str):
        return False
    dsn = dsn.strip()
    if len(dsn) < 20:
        return False
    try:
        u = urlparse(dsn)
    except Exception:
        return False

    if u.scheme not in ("http", "https"):
        return False
    if not u.username:
        return False
    if u.password:
        return False
    if not u.hostname:
        return False

    # Host must look like sentry.io / *.sentry.io / ingest.*.sentry.io / *.ingest.sentry.io
    host = u.hostname.lower()
    if not (host == "sentry.io" or host.endswith(".sentry.io")):
        return False

    key = u.username.strip()
    if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
        return False

    path = (u.path or "").strip("/")
    if not re.fullmatch(r"\d{6,20}", path):
        return False

    # Also ensure no query/fragment required; allow but don't require
    return True

def main():
    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    findings = []
    # Detect Sentry DSN pattern
    if isinstance(leaked_secret, str) and re.search(r"https?://[A-Za-z0-9]+@[^/\s]+/\d+", leaked_secret):
        findings.append(("sentry_dsn", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; do not output [ERROR]
        sys.stdout.write("[INVALID]\n")