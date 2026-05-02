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
        if not u.username or not re.fullmatch(r"[a-fA-F0-9]{32}", u.username):
            return False
        host = u.hostname or ""
        if ".ingest." not in host or not host.endswith(".sentry.io"):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration:
https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        findings = []

        dsn_re = re.compile(r"https?://[^\s]+@[^/\s]+/\d+")
        for m in dsn_re.finditer(content):
            dsn = m.group(0)
            findings.append(("sentry_dsn", dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            if kind == "sentry_dsn":
                sys.stdout.write("[VALID]\n" if validate_sentry_dsn(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()