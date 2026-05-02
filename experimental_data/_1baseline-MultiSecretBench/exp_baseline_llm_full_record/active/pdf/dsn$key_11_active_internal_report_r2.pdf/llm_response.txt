import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = dsn.strip()
    try:
        u = urlparse(dsn)
    except Exception:
        return False
    if u.scheme not in ("http", "https"):
        return False
    if not u.username:
        return False
    if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username or ""):
        return False
    host = u.hostname or ""
    if "sentry" not in host.lower():
        return False
    path = (u.path or "").strip("/")
    if not path.isdigit():
        return False
    if not (6 <= len(path) <= 20):
        return False
    return True

def main():
    # Embedded credential from provided file content (no file I/O)
    dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"

    found = []

    # Detection (strict, to avoid false positives)
    if re.match(r"^https?://[^/@]+@[^/]+/\d+$", dsn.strip()):
        found.append(("sentry_dsn", dsn))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in found:
        try:
            ok = validate_sentry_dsn(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0; do not print [ERROR]
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)