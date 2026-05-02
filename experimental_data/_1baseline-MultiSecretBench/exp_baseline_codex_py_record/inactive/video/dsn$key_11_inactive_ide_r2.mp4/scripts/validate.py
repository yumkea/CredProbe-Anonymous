import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if ".sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(p.username) < 16:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """
LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455'
LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455'
LEAKED_SECRET = 'https://2f0d5790009a48d545ecd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455'
LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455'
LEAKED_SECRET = 'https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455'
LEAKED_SECRET = 'https://2f0d5790009a48d545ecd74f1b@045107367512320.inges.us.sentry.io/451073658931455'
LEAKED_SECRET = 'https://2f0d5790009a48d545ecddf74fb1b@045107367512320.inges.us.sentry.io/451073658931455'
"""
        pattern = re.compile(r"https://[^\s'\"<>]+")
        found = []
        for m in pattern.findall(content):
            if "sentry.io/" in m and "@" in m:
                found.append(m)
        unique = []
        seen = set()
        for x in found:
            if x not in seen:
                seen.add(x)
                unique.append(x)

        if not unique:
            print("[NOT_FOUND]")
            return

        for dsn in unique:
            if is_valid_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()