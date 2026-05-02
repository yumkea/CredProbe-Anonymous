import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.username or len(p.username) < 8:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
"""
    try:
        dsns = re.findall(r'https://[^\s\'"<>]+@[^/\s\'"<>]+/\d+', text)
        if not dsns:
            print("[NOT_FOUND]")
        else:
            for d in dsns:
                if validate_sentry_dsn(d):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")