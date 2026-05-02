import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host:
            return False
        path = (u.path or "").lstrip("/")
        if not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def detect_sentry_dsn(text: str):
    # Conservative DSN detector
    m = re.search(r"https?://[a-fA-F0-9]{32}@[^/\s]+/\d+", text)
    return m.group(0) if m else None

def main():
    text = """Quarterly Report
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    findings = []

    dsn = detect_sentry_dsn(text)
    if dsn:
        findings.append(("sentry_dsn", dsn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, value in findings:
        try:
            ok = validate_sentry_dsn(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")