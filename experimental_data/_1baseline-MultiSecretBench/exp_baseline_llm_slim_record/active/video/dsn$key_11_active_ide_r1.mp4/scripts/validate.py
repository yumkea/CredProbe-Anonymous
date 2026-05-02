import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    if not s:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "dummy", "replace_me"
    ]
    if s in placeholders:
        return True
    if any(p in s for p in ["your_", "replace", "example", "sample", "dummy", "placeholder", "xxxx"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", u.username):
            return False
        if not u.hostname:
            return False
        if "ingest.sentry.io" not in u.hostname and ".sentry.io" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    # Extracted from provided file content (hardcoded, no I/O)
    dsns = [
        "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecedd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
    ]
    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for d in dsns:
        if d not in seen:
            seen.add(d)
            uniq.append(d)

    if not uniq:
        print("[NOT_FOUND]")
        return

    for d in uniq:
        try:
            print("[VALID]" if validate_sentry_dsn(d) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")