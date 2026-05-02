import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or len(userinfo) < 8:
            return False
        if not host:
            return False
        if ".sentry.io" not in host and ".ingest.sentry.io" not in host and ".inges.us.sentry.io" not in host:
            return False
        path = p.path.strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        dsn_pattern = re.compile(r'https?://[^\s]+@[^/\s]+/\d+')
        found = dsn_pattern.findall(text)

        if not found:
            print("[NOT_FOUND]")
            return

        for dsn in found:
            if is_valid_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()