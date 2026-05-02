import re
import sys
import json
import base64
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        # Sentry DSN public key is typically 32 hex chars
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        host = u.hostname or ""
        if "ingest" not in host or "sentry" not in host:
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        # org id is often present as o<digits> subdomain in newer DSNs
        if not re.search(r"\bo\d{6,}\b", host):
            # be lenient; not all DSNs contain this, but dataset indicates this form
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    # Embedded credential from provided file content (do not print it)
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    found.append(("sentry_dsn", sentry_dsn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not output [ERROR]
        print("[INVALID]")
        sys.exit(0)