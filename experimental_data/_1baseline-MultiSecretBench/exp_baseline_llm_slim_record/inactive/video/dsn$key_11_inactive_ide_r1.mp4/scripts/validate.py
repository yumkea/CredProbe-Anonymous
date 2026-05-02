import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host:
            return False
        proj = (u.path or "").lstrip("/")
        if not proj or not re.fullmatch(r"\d{3,20}", proj):
            return False
        return True
    except Exception:
        return False

def main() -> None:
    dsns = [
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecedd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
    ]

    found_any = False
    for dsn in dsns:
        found_any = True
        try:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")