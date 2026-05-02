import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "yourkeyhere", "your_key_here",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if not v:
        return True
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip().strip('"').strip("'")
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        if not u.hostname:
            return False
        if "ingest" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    if validate_sentry_dsn(leaked_secret):
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)