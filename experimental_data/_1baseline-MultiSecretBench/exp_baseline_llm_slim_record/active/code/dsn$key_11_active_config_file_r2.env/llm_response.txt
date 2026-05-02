import re
import sys
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-f0-9]{32}", u.username, re.IGNORECASE):
            return False
        if not u.hostname:
            return False
        if "ingest" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        if u.password is not None and u.password != "":
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        if validate_sentry_dsn(leaked_secret):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)