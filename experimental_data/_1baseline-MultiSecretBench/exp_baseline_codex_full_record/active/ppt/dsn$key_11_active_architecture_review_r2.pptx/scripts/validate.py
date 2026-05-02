import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not re.fullmatch(r"[A-Fa-f0-9]{32}", userinfo):
            return False
        if not host:
            return False
        if not re.search(r"\.ingest(\.[a-z]{2})?\.sentry\.io$", host):
            return False
        path = p.path.strip("/")
        if not re.fullmatch(r"\d{10,}", path):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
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
        dsn_matches = re.findall(r"https?://[^\s\"']+@[^/\s\"']+/\d+", text)
        for dsn in dsn_matches:
            findings.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")