import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "example", "test", "sample", "null", "none", "n/a"
    ]
    if not v:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    dsn = dsn.strip().strip('"').strip("'")
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in (u.hostname or ""):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{20,64}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        if ".ingest." not in (u.hostname or ""):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
    if leaked_secret:
        findings.append(("sentry_dsn", leaked_secret))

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

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)