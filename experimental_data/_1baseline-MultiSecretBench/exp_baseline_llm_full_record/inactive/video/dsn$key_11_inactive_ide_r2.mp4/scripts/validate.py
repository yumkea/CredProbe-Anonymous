import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if "sentry" not in host.lower():
            return False
        if host.lower().endswith(".ingest.sentry.io"):
            pass
        else:
            # allow some variants, but must contain "sentry.io"
            if "sentry.io" not in host.lower():
                return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    # Extracted DSNs from provided file content
    dsns = [
        "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
        "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
    ]

    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for d in dsns:
        if d not in seen:
            seen.add(d)
            uniq.append(d)

    if not uniq:
        print("[NOT_FOUND]")
        return

    for dsn in uniq:
        try:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark non-zero exit as [ERROR]
        # Print INVALID for unexpected runtime issues
        print("[INVALID]")