import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        if "sentry.io" not in p.hostname:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
"""
        dsn_pattern = re.compile(r'https?://[^\s]+@[^/\s]+/\d+')
        found = dsn_pattern.findall(text)

        if not found:
            print("[NOT_FOUND]")
            return

        for dsn in found:
            if validate_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()