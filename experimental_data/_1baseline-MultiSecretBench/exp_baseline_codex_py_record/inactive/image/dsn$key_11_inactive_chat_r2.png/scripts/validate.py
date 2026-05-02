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
        if not re.fullmatch(r"\d+", p.path.strip("/")):
            return False
        host_ok = (
            "sentry.io" in p.hostname
            or ".sentry.io" in p.hostname
            or "ingest." in p.hostname
            or ".ingest." in p.hostname
            or ".inges." in p.hostname
        )
        if not host_ok:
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
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly:
https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        dsn_pattern = re.compile(r'https?://[^\s]+@[^\s/]+/\d+')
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