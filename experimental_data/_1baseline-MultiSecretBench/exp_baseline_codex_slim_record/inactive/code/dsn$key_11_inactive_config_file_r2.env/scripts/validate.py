import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "undefined", "replace_me"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        if not re.fullmatch(r"[A-Za-z0-9]{16,64}", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        secret_type = "Sentry DSN"

        if secret_type.lower() == "sentry dsn" and leaked_secret:
            findings.append(validate_sentry_dsn(leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()