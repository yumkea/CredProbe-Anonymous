import re
import base64
import json
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder",
        "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v or "your" in v and "key" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        host = u.hostname or ""
        if "." not in host:
            return False
        if "sentry.io" not in host.lower():
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        if u.password is not None and len(u.password) > 0:
            return False
        if u.query or u.fragment:
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False
    results = []

    dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
    found_any = True
    try:
        results.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return
    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")