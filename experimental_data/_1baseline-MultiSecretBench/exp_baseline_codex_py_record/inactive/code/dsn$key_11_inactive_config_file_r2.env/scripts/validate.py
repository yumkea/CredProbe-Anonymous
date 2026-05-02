import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower().strip('"').strip("'")
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "none", "null", "undefined", "dummy"
    }
    return s in placeholders or s == ""

def validate_sentry_dsn(dsn):
    try:
        if is_placeholder(dsn):
            return False
        p = urlparse(dsn.strip().strip('"').strip("'"))
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        if "sentry.io" not in p.hostname.lower():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        findings = []

        if leaked_secret:
            findings.append(("sentry_dsn", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()