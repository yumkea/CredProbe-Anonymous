import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your api key", "your_token_here",
        "yourtokenhere", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "test", "dummy", "sample", "replace_me", "replace-me", "redacted"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.username or not re.fullmatch(r"[a-f0-9]{32}", u.username):
        return False
    if not u.hostname:
        return False
    # Accept various sentry ingest hostnames, but require "sentry" and "ingest" somewhere to reduce false positives
    host = u.hostname.lower()
    if "sentry" not in host or "ingest" not in host:
        return False
    # org id format: o<digits>
    if not re.match(r"^o\d+(\.|$)", host):
        return False
    # path: /<project_id>
    path = (u.path or "").strip("/")
    if not re.fullmatch(r"\d+", path):
        return False
    return True

def main():
    found_validations = []

    # Extracted exact credential from provided file content (hardcoded; no file I/O).
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Validate Sentry DSN (format check per requirements)
    if sentry_dsn and not is_placeholder(sentry_dsn):
        found_validations.append(validate_sentry_dsn(sentry_dsn))

    if not found_validations:
        print("[NOT_FOUND]")
        return

    for ok in found_validations:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for runtime issues and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)