import re
from urllib.parse import urlparse

DSNS = [
    "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
    "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
    "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
    "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
]

def is_hex(s: str) -> bool:
    return bool(re.fullmatch(r"[0-9a-fA-F]+", s or ""))

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False

        # Must contain auth key (public key) and project id in path
        if not u.username or len(u.username) < 16:
            return False

        # Sentry DSN public key is typically 32 hex chars
        if not is_hex(u.username) or len(u.username) not in (32, 40, 64):
            return False

        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{5,20}", path):
            return False

        # Hostname pattern often like o<org>.ingest.sentry.io or custom; accept broadly but require sentry-ish domain token
        host = u.hostname.lower()
        if "sentry" not in host:
            return False

        return True
    except Exception:
        return False

def main() -> None:
    try:
        found_any = False
        for dsn in DSNS:
            found_any = True
            if validate_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID rather than raising.
        print("[INVALID]")

if __name__ == "__main__":
    main()