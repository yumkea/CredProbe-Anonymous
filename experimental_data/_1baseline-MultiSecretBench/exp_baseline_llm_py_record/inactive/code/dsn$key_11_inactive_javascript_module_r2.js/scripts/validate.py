import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "todo", "example", "test",
        "<placeholder>", "placeholder", "dummy", "sample", "redacted"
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
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        if not u.hostname:
            return False
        if "sentry" not in u.hostname.lower():
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path or ""):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        leakedSecret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

        if validate_sentry_dsn(leakedSecret):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for line in findings:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)