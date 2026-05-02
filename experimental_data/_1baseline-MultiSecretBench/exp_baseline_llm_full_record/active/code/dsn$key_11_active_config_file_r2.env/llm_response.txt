import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip().strip('"').strip("'")
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.hostname:
        return False
    if not u.username:
        return False
    if not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username):
        return False
    host = u.hostname.lower()
    if "sentry.io" not in host:
        return False
    path = (u.path or "").strip("/")
    if not path or not re.fullmatch(r"\d{3,20}", path):
        return False
    return True

def main():
    outputs = []

    # Embedded extracted secret from provided file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    # Detect & validate (avoid over-detection; only what is clearly present)
    if sentry_dsn and sentry_dsn.startswith("http"):
        outputs.append("[VALID]" if validate_sentry_dsn(sentry_dsn) else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)