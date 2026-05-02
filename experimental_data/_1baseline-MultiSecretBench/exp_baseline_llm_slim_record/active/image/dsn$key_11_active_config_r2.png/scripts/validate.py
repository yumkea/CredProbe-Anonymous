import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if "ingest.sentry.io" not in u.hostname:
            return False
        if not u.username or not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    found_any = True
    try:
        print("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on unexpected failures
        print("[INVALID]")