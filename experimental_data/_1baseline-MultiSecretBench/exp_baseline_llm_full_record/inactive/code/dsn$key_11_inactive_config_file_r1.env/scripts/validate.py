import re, sys
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    v2 = v.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "redacted", "none", "null"
    ]
    return any(p in v2 for p in placeholders) or v2 in ("",)

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        if not u.path or u.path == "/":
            return False
        proj = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,20}", proj or ""):
            return False
        if not re.fullmatch(r"[a-f0-9]{10,64}", u.username.lower()):
            return False
        if not re.search(r"(?:^|\.)sentry\.io$", u.hostname) and "sentry" not in u.hostname.lower():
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
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in findings:
        ok = False
        try:
            if typ == "sentry_dsn":
                ok = validate_sentry_dsn(val)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass