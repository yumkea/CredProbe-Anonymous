import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined", "sample"
    }
    return s in placeholders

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
        # Accept common sentry host patterns, including possible typos in leaked data
        host_ok = ("sentry.io" in p.hostname) or ("sentry" in p.hostname)
        if not host_ok:
            return False
        project = p.path.strip("/")
        if not re.fullmatch(r"\d+", project):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        found = False

        # Detect Sentry DSN from provided content
        if leaked_secret:
            found = True
            if validate_sentry_dsn(leaked_secret):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")