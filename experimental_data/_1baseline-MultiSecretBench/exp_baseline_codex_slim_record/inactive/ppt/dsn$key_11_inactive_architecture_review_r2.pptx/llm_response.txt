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
        if "sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = re.findall(r'https?://[^\s\'"]+', content)
        labels = []
        for v in found:
            if "sentry.io" in v:
                labels.append("[VALID]" if is_valid_sentry_dsn(v) else "[INVALID]")
        if not labels:
            print("[NOT_FOUND]")
        else:
            for lb in labels:
                print(lb)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()