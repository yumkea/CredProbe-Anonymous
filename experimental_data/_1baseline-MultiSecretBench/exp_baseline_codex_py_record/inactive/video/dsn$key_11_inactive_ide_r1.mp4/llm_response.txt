import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.username or not re.fullmatch(r"[A-Fa-f0-9]{16,64}", p.username):
            return False
        if not p.hostname:
            return False
        if ".sentry.io" not in p.hostname:
            return False
        if "ingest" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        dsns = [
            "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecedd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455",
            "https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455",
        ]
        for dsn in dsns:
            if is_valid_sentry_dsn(dsn):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()