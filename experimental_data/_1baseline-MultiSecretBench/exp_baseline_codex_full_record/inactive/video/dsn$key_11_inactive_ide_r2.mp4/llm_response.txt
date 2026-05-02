import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        host = p.hostname
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(path) < 6:
            return False
        if not re.fullmatch(r"[A-Za-z0-9]{16,64}", p.username):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        dsns = [
            "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
        ]
        if not dsns:
            print("[NOT_FOUND]")
        else:
            for d in dsns:
                print("[VALID]" if is_valid_sentry_dsn(d) else "[INVALID]")
    except Exception:
        print("[INVALID]")