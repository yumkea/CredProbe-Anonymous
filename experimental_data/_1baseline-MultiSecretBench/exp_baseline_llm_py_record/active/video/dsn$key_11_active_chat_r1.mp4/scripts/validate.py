import re
import sys
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host.lower():
            return False
        if not host.lower().startswith("o"):
            return False
        if not re.fullmatch(r"o\d+", host.split(".")[0], flags=0):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    dsns = [
        "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        "https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456",
        # These appear in text but are not valid DSNs (missing @host/path or wrong host); included for validation output.
        "https://2f0d5790009a48d545ecdd4f74fb197",
        "https://2f0d5790009a48d545ecd4f74fb197",
        "https://2f0d5790009a48d545ecdd4f74fb197b0e451073675231320.inspect.centrin/451073675893",
    ]

    found_any = False
    for dsn in dsns:
        found_any = True
        try:
            if is_valid_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        print("[INVALID]")
        sys.exit(0)