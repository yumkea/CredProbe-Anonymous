import re
import sys
import json
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
    "yourtoken", "your_token", "yoursecret", "your_secret", "todo", "tbd", "xxx", "xxxx",
    "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{4,}", v or ""):
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", key):
            return False
        if not u.hostname:
            return False
        host = u.hostname
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    # Embedded content-derived secret/PII values (do not read files)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect: Sentry DSN
    if sentry_dsn and sentry_dsn.startswith("http"):
        found.append(("sentry_dsn", sentry_dsn))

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
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass