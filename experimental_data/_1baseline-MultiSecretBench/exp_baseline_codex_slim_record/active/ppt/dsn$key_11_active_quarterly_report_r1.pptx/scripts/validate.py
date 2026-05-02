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
        host = p.hostname.lower()
        if "ingest" not in host or "sentry.io" not in host:
            return False
        path = p.path.strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        if len(p.username) < 16:
            return False
        if not re.fullmatch(r"[A-Za-z0-9]+", p.username):
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        dsn_matches = re.findall(r'https?://[^\s]+@[^/\s]+/\d+', text)
        for dsn in dsn_matches:
            if is_valid_sentry_dsn(dsn):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()