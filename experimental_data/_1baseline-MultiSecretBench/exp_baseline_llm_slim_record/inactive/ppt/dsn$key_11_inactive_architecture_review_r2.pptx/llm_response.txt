import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{8,64}", u.username):
            return False
        if u.password not in (None, ""):
            return False
        if not u.hostname:
            return False
        if "sentry" not in u.hostname.lower():
            return False
        path = (u.path or "").lstrip("/")
        if not path or not re.fullmatch(r"\d{3,20}", path):
            return False
        if u.query or u.fragment:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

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

    # Extract Sentry DSN-like URLs
    dsn_candidates = re.findall(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d+", text)
    # Also consider "Credential: <value>" pattern
    for m in re.finditer(r"Credential:\s*(https?://\S+)", text):
        dsn_candidates.append(m.group(1).strip())

    # Deduplicate while preserving order
    seen = set()
    dsns = []
    for c in dsn_candidates:
        c2 = c.strip().rstrip(").,;")
        if c2 not in seen:
            seen.add(c2)
            dsns.append(c2)

    for dsn in dsns:
        try:
            findings.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")
        except Exception:
            findings.append("[INVALID]")

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(findings) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; label as invalid on unexpected errors
        sys.stdout.write("[INVALID]\n")