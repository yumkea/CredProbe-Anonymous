import re
import sys
import base64
import json
from urllib.parse import urlparse

PLACEHOLDERS = {
    "", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "your-token-here", "yourtokenhere", "todo", "tbd", "example", "test", "placeholder", "<placeholder>",
    "null", "none", "n/a", "na"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{4,}", lv):
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    if not isinstance(dsn, str):
        return False
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if "sentry.io" not in u.hostname:
        return False
    if not u.username:
        return False
    if not re.fullmatch(r"[a-fA-F0-9]{16,64}", u.username):
        return False
    proj = (u.path or "").strip("/")
    if not proj or not re.fullmatch(r"\d{3,32}", proj):
        return False
    if not (u.hostname.startswith("o") or ".ingest." in u.hostname):
        return False
    return True

def main():
    try:
        candidates = [
            "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
            "https://2f0d5790009a48d545eccdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        ]

        seen = set()
        dsns = []
        for c in candidates:
            c = c.strip()
            if c and c not in seen:
                seen.add(c)
                dsns.append(c)

        if not dsns:
            print("[NOT_FOUND]")
            return

        for dsn in dsns:
            ok = False
            try:
                ok = validate_sentry_dsn(dsn)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()