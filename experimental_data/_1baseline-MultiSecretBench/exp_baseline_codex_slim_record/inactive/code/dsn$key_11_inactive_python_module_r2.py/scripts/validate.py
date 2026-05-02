import re
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example", "test", "dummy", "sample"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        host = p.hostname.lower()
        if ".sentry.io" not in host:
            return False
        proj = p.path.strip("/")
        if not proj.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    if re.search(r"^https?://[^@\s]+@[^/\s]+/\d+$", leaked_secret):
        findings.append(("sentry_dsn", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")