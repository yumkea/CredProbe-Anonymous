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
        if "sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not path.isdigit():
            return False
        if not re.fullmatch(r"[A-Za-z0-9]{8,}", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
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
        dsns = re.findall(r'https?://[^\s]+', text)
        found_any = False
        for v in dsns:
            if "sentry.io/" in v and "@" in v:
                found_any = True
                print("[VALID]" if validate_sentry_dsn(v) else "[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()