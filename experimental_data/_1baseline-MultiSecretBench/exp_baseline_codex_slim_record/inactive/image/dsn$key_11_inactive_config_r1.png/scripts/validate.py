import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "undefined"
    }
    return s in placeholders

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if "@" not in p.netloc:
            return False
        key, host = p.netloc.split("@", 1)
        if not key or len(key) < 8:
            return False
        if not host:
            return False
        if ".ingest.sentry.io" not in host:
            return False
        path = p.path.strip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
        found_any = False

        if leaked_secret:
            found_any = True
            print("[VALID]" if validate_sentry_dsn(leaked_secret) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()