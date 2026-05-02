import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if not re.match(r"^[A-Za-z0-9]+$", p.username):
            return False
        if not re.match(r"^o\d+\.[A-Za-z0-9.-]*sentry\.io$", p.hostname):
            return False
        path = p.path.strip("/")
        if not re.match(r"^\d+$", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        dsn_matches = re.findall(r"https://[^\s@]+@[^\s/]+/[0-9]+", text)
        for dsn in dsn_matches:
            findings.append(("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]"))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for label in findings:
                print(label)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()