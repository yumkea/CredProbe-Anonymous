import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in u.hostname.lower():
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.strip("/").split("/")[0]
        if not re.fullmatch(r"\d{3,}", project_id):
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{8,}", u.username):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"

    if leaked_secret and leaked_secret.startswith(("http://", "https://")) and "sentry" in leaked_secret.lower():
        findings.append(("sentry_dsn", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        try:
            if kind == "sentry_dsn":
                sys.stdout.write("[VALID]\n" if validate_sentry_dsn(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass