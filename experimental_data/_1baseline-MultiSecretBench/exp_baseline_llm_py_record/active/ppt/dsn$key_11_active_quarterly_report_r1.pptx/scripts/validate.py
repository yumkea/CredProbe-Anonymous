import re
import sys
import json
import base64
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    if not isinstance(dsn, str) or not dsn:
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host.lower():
            return False
        path = (u.path or "").strip("/")
        if not path:
            return False
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False

        dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
        found_any = True
        print("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)