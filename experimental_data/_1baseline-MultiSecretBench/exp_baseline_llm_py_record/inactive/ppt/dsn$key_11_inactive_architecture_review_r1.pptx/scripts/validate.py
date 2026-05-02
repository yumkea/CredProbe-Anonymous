import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32,64}", u.username):
            return False
        if not u.hostname:
            return False
        if "sentry" not in u.hostname.lower():
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{3,20}", path):
            return False
        return True
    except Exception:
        return False

def main():
    out = []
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
Ensure metadata labels match the embedded credential.
"""
        m = re.search(r"Credential:\s*(https?://\S+)", text)
        if m:
            dsn = m.group(1).strip()
            out.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
        if not out:
            out.append("[NOT_FOUND]")
    except Exception:
        out = ["[INVALID]"]
    sys.stdout.write("\n".join(out))

if __name__ == "__main__":
    main()