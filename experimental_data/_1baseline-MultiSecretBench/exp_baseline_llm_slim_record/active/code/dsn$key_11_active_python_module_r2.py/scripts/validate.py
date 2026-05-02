import re
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "bd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace_me", "replace-me", "insert_", "insert-"]):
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
        if not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{4,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    found = 0
    try:
        leaked_secret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        if leaked_secret:
            found += 1
            print("[VALID]" if validate_sentry_dsn(leaked_secret) else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid for this detected item if any, else still must exit 0.
        if found > 0:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")
        return

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()