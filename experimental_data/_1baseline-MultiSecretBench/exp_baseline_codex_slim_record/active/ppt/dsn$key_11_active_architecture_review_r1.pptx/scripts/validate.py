import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        auth, host = p.netloc.split("@", 1)
        if not re.fullmatch(r"[a-fA-F0-9]{32}", auth):
            return False
        if not re.fullmatch(r"o\d+\.ingest(?:\.[a-z]{2,})?\.sentry\.io", host):
            return False
        proj = p.path.strip("/")
        if not re.fullmatch(r"\d+", proj):
            return False
        return True
    except Exception:
        return False

def main():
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
        dsn_pattern = r"https://[A-Za-z0-9]+@o\d+\.ingest(?:\.[a-z]{2,})?\.sentry\.io/\d+"
        dsns = re.findall(dsn_pattern, text)
        for dsn in dsns:
            findings.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()