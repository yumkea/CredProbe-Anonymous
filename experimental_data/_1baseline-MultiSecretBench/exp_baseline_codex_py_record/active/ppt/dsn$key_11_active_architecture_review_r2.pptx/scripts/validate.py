import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not re.fullmatch(r"[a-fA-F0-9]{32}", userinfo):
            return False
        if not host.endswith(".ingest.us.sentry.io") and not re.search(r"\.ingest(\.[a-z0-9-]+)?\.sentry\.io$", host):
            return False
        project = p.path.lstrip("/")
        if not re.fullmatch(r"\d{6,}", project):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = re.findall(r'https://[^\s]+@[^/\s]+/\d+', content)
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