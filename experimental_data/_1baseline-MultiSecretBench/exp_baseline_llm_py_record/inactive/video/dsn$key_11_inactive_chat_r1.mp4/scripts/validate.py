import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        # Sentry DSN key is typically 32 hex chars, but allow 20-64 hex to be lenient
        if not re.fullmatch(r"[0-9a-fA-F]{20,64}", u.username):
            return False
        if u.password not in (None, ""):
            return False
        host = u.hostname or ""
        # Typical host like o123.ingest.sentry.io (or regional), allow sentry.io domains
        if "sentry.io" not in host:
            return False
        # Must include org slug like o<number>
        if not re.search(r"\bo\d+\b", host):
            return False
        # Must include project id path /<digits>
        path = (u.path or "").lstrip("/")
        if not re.fullmatch(r"\d{3,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    # Extracted candidates from provided file content
    candidates = [
        "https://2f0d5790009a48d545ecdd74fb1b@o4",
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455",
    ]

    # Deduplicate while preserving order
    seen = set()
    secrets = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            secrets.append(c)

    if not secrets:
        print("[NOT_FOUND]")
        return

    for dsn in secrets:
        try:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for safety
        print("[INVALID]")