import re
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        if leaked_secret:
            if validate_sentry_dsn(leaked_secret):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")