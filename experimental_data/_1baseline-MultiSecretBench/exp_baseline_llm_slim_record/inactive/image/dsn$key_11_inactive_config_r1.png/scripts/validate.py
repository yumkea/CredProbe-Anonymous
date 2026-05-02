import re
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder", "xxx", "xxxx",
        "test", "null", "none"
    ]
    return v in placeholders or (len(v) <= 3 and set(v) <= {"x", "*", "_"})

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        # Sentry DSN public key is typically hex-ish; be a bit lenient but require reasonable length
        if len(u.username) < 8:
            return False
        if not re.fullmatch(r"[A-Za-z0-9]+", u.username):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        # Host often contains "sentry.io" somewhere; allow subdomains/regions
        if "sentry.io" not in u.hostname:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []
    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    # Detect Sentry DSN
    if leaked_secret and leaked_secret.startswith("http"):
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
        # Must exit 0 and not crash; output INVALID if unexpected top-level error
        print("[INVALID]")