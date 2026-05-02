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
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", key):
            return False
        host = u.hostname or ""
        if "sentry" not in host.lower():
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{3,20}", path):
            return False
        if u.password is not None or u.params or u.query or u.fragment:
            return False
        return True
    except Exception:
        return False

def main():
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
        found = []

        # Sentry DSN detection (slightly tolerant host, but require key@host/project)
        dsn_regex = re.compile(r"https?://([0-9a-fA-F]{16,64})@([A-Za-z0-9.\-]+)/(\\d{3,20}|\d{3,20})")
        for m in dsn_regex.finditer(text):
            dsn = m.group(0)
            found.append(("sentry_dsn", dsn))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; output INVALID per found item, but if none, still INVALID to keep exit 0.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()