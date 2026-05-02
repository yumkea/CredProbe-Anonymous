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
        if ".sentry.io" not in p.hostname and ".ingest.sentry.io" not in p.hostname and ".inges.us.sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration:
https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        dsn_pattern = re.compile(r'https?://[^\s@]+@[^\s/]+/\d+')
        dsns = dsn_pattern.findall(text)

        if not dsns:
            print("[NOT_FOUND]")
            return

        for dsn in dsns:
            if validate_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()