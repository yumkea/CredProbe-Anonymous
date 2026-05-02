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
        if "sentry.io" not in p.hostname.lower():
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Mina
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
        dsns = re.findall(r'https?://[^\s\'"]+@[^/\s\'"]+\.sentry\.io/\d+', content, flags=re.IGNORECASE)
        if not dsns:
            print("[NOT_FOUND]")
        else:
            for dsn in dsns:
                print("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
    except Exception:
        print("[INVALID]")