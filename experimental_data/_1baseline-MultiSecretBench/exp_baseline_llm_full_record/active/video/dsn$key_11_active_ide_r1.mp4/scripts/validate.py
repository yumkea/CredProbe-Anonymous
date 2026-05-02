import re
import sys
from urllib.parse import urlparse

PLACEHOLDERS = {
    "", "null", "none", "nil", "n/a", "na",
    "changeme", "change_me", "change-me",
    "your_key_here", "your-key-here", "yourapikey", "your_api_key", "your_api_key_here",
    "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder",
    "example", "test", "dummy",
}

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().strip('"').strip("'").strip()
    tl = t.lower()
    if tl in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", tl):
        return True
    if "your" in tl and ("key" in tl or "token" in tl or "secret" in tl or "password" in tl):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
            return False
        host = u.hostname or ""
        # Common Sentry hosts look like: o<org>.ingest.<region>.sentry.io
        # Accept also sentry.io / ingest.sentry.io variants.
        if "sentry.io" not in host:
            return False
        if "ingest" not in host and host != "sentry.io" and not host.endswith(".sentry.io"):
            return False
        # project id path: /<digits>
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main() -> None:
    try:
        candidates = [
            "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecedd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        ]

        # Deduplicate while preserving order
        seen = set()
        dsns = []
        for c in candidates:
            if c not in seen:
                seen.add(c)
                dsns.append(c)

        if not dsns:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for dsn in dsns:
            sys.stdout.write("[VALID]\n" if validate_sentry_dsn(dsn) else "[INVALID]\n")
    except Exception:
        # Must not raise; treat as invalid validation outcome
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()