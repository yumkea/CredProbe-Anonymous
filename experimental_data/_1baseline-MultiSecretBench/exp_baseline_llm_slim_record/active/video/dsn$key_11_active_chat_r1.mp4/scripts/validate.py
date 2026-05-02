import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-f0-9]{32}", u.username):
            return False
        if not u.hostname:
            return False
        if not re.search(r"\.sentry\.io$", u.hostname):
            return False
        path = (u.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        if not u.hostname.startswith("o") or not re.fullmatch(r"o\d+\..+", u.hostname):
            return False
        return True
    except Exception:
        return False

def main():
    # Extracted candidates from provided file content (hardcoded; no file I/O).
    candidates = [
        "https://2f0d5790009a48d545ecdd4f74fb197",
        "https://2f0d5790009a48d545ecd4f74fb197",
        "https://2f0d5790009a48d545ecdd4f74fb197b0e451073675231320.inspect.centrin/451073675893",
        "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
    ]

    # De-duplicate while preserving order
    seen = set()
    dsns = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            dsns.append(c)

    if not dsns:
        print("[NOT_FOUND]")
        return

    for dsn in dsns:
        try:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected issues.
        print("[INVALID]")