import re
from urllib.parse import urlparse

def is_sentry_dsn_valid(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if ".sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        if len(p.username) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    if leaked_secret:
        if is_sentry_dsn_valid(leaked_secret):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")