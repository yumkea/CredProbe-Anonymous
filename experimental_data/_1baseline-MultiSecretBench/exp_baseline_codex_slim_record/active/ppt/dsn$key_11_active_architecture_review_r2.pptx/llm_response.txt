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
        if ".ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        if len(p.username) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        pattern = re.compile(r'https?://[^\s]+@[^/\s]+/\d+')
        matches = pattern.findall(text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            print("[VALID]" if is_valid_sentry_dsn(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()