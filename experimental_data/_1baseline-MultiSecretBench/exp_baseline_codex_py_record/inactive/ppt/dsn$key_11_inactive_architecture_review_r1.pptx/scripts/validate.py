import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or len(userinfo) < 8:
            return False
        if not host:
            return False
        if not re.search(r"ingest|inges", host):
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    results = []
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
Ensure metadata labels match the embedded credential."""
        dsn_matches = re.findall(r'https?://[^\s]+', text)
        for dsn in dsn_matches:
            if "sentry.io" in dsn:
                results.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()