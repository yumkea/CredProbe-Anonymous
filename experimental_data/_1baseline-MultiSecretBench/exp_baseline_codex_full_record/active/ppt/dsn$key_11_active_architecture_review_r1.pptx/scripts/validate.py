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
        if "ingest.sentry.io" not in p.hostname and ".ingest." not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        if len(path) < 6:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", p.username):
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
        dsn_matches = re.findall(r'https?://[^\s"\']+@[^/\s"\']+/[0-9]+', text)
        if not dsn_matches:
            print("[NOT_FOUND]")
            return
        for dsn in dsn_matches:
            print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()