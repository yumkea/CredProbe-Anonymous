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
        "changeme", "change_me", "todo", "tbd", "xxx", "xxxx", "your_key_here", "your-api-key",
        "<placeholder>", "placeholder", "example", "sample", "test", "dummy", "redacted"
    ]
    return v in placeholders or any(p in v for p in ["your_", "your-", "replace_me", "replace-me"])

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if is_placeholder(u.username):
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32,64}", u.username):
            return False
        if not re.search(r"\bingest\b", u.hostname):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        findings.append(("sentry_dsn", sentry_dsn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)