import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        # Sentry DSN key commonly 32 hex chars
        if not re.fullmatch(r"[a-fA-F0-9]{32}", u.username):
            return False
        # Project id should be numeric in path
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        # Host should look like Sentry ingest endpoint
        if "ingest" not in u.hostname or "sentry" not in u.hostname:
            return False
        return True
    except Exception:
        return False

def main():
    # Extracted from provided file content
    secrets = [
        "https://2f0d5790009a48d545ecd4f74fb197b@0a4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545eccdd4f74fb197b@04510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
    ]

    found_any = False
    for dsn in secrets:
        found_any = True
        try:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()