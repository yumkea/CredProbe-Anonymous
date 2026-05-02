import re, sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "xxx", "example", "<placeholder>", "placeholder", "test", "sample", "inactive"
    ]
    return t in placeholders or any(p in t for p in ["your_", "replace_me"])

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc:
            return False
        if "@" not in u.netloc:
            return False
        auth, host = u.netloc.split("@", 1)
        if not auth or not host:
            return False
        if ":" in auth:
            key, _ = auth.split(":", 1)
        else:
            key = auth
        if not re.fullmatch(r"[a-fA-F0-9]{8,64}", key or ""):
            return False
        if not re.search(r"(?:^|\.)(?:sentry\.io|ingest\.sentry\.io)$", host):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    # Embedded extracted value(s) from provided file content:
    sentry_dsn = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
    found.append(("sentry_dsn", sentry_dsn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if is_placeholder(val):
                print("[INVALID]")
                continue
            if kind == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline treats crash as [ERROR]
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)