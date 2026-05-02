import re
import sys
import json
import base64
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        # Sentry DSN typically has no password, uses public key in username
        if u.password is not None and u.password != "":
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        host = u.hostname.lower()
        if "sentry.io" not in host:
            return False
        # allow regional/typo-ish subdomains; require "ingest" somewhere as common DSN format
        if "ingest" not in host:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Quarterly Report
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
        found = []

        # Sentry DSN
        for m in re.finditer(r"https?://[^\s\"'<>]+@[^/\s\"'<>]+/\d{3,20}", content):
            found.append(("sentry_dsn", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # must not crash; treat as invalid validation outcome
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()