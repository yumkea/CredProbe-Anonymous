import re
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token", "your_token", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "sample", "dummy"
    ]
    return (v in placeholders) or any(p in v for p in ["<", ">", "xxxx", "yyyy"])

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            return False
        host = (u.hostname or "").lower()
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    found.append(("sentry_dsn", dsn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = False
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)