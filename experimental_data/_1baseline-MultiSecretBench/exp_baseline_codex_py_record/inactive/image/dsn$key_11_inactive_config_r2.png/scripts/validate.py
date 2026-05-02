import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined"
    }
    return s in placeholders

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.netloc:
            return False
        if not p.path or p.path == "/":
            return False
        project = p.path.strip("/").split("/")[-1]
        if not re.fullmatch(r"\d+", project):
            return False
        host = p.hostname or ""
        if "sentry.io" not in host:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

        if leaked_secret:
            findings.append(validate_sentry_dsn(leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")