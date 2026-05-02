import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if not p.username or not re.fullmatch(r"[A-Fa-f0-9]{32}", p.username):
            return False
        if "ingest.sentry.io" not in p.hostname and ".ingest." not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    findings = []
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
        dsn_matches = re.findall(r'https?://[^\s]+', text)
        for m in dsn_matches:
            if "sentry.io" in m and "@" in m:
                findings.append(("sentry_dsn", m))
    except Exception:
        print("[INVALID]")
        return

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, value in findings:
        try:
            if typ == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")