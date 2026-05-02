import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if not u.username:
        return False
    # Host commonly like: o<digits>.ingest.sentry.io ; allow broader but require 'sentry'
    host = u.hostname.lower()
    if "sentry" not in host:
        return False
    # Path should include project id (digits), typically single segment
    path = (u.path or "").strip("/")
    if not path:
        return False
    # accept first numeric segment as project id
    seg = path.split("/")[0]
    if not re.fullmatch(r"\d{3,}", seg):
        return False
    # key should be hex-like 32 chars typically
    if not re.fullmatch(r"[a-fA-F0-9]{16,64}", u.username):
        return False
    return True

def main():
    found = []

    # Extracted from provided file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
    # validate DSN format (no live network validation required per spec)
    if sentry_dsn and "@" in sentry_dsn and "sentry" in sentry_dsn.lower():
        found.append(("sentry_dsn", sentry_dsn))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID on unexpected failure
        sys.stdout.write("[INVALID]\n")