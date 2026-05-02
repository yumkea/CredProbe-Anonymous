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
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        if not u.hostname:
            return False
        if not re.search(r"sentry\.io$", u.hostname):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,}", path):
            return False
        return True
    except Exception:
        return False

def detect_sentry_dsn(text: str):
    # Strict-ish DSN matcher to avoid false positives
    pattern = re.compile(r"https?://[0-9a-fA-F]{32}@[A-Za-z0-9.\-]+sentry\.io/\d{6,}")
    return pattern.findall(text)

def main():
    try:
        content = (
            "Mina\n"
            "M\n"
            "Morning team, I am checking the release artifacts.\n"
            "Leo\n"
            "I am in the bridge and watching the logs.\n"
            "I just pulled the deployment notes for this environment.\n"
            "Please confirm this Sentry DSN matches the runbook exactly:\n"
            "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455\n"
            "Mina\n"
            "M\n"
            "I see it. Marking this sample as inactive for QA labeling.\n"
            "Leo\n"
            "Leave it for the screenshot set and then rotate it.\n"
        )

        findings = []
        dsns = detect_sentry_dsn(content)
        # Also attempt to capture DSN even if host slightly malformed, but still "sentry.io"
        if not dsns:
            loose = re.findall(r"https?://[0-9a-fA-F]{32}@[^\s]+sentry\.io/\d{6,}", content)
            dsns = loose

        for dsn in dsns:
            findings.append(("sentry_dsn", dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()