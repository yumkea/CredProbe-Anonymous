import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "replace", "placeholder"]):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-f0-9]{8,64}", key):
            return False
        if not u.hostname:
            return False
        host = u.hostname.strip().lower()
        if "sentry.io" not in host:
            return False
        if not u.path or u.path == "/":
            return False
        m = re.fullmatch(r"/(\d+)", u.path)
        if not m:
            return False
        project_id = m.group(1)
        if not (1 <= len(project_id) <= 20):
            return False
        return True
    except Exception:
        return False

def extract_sentry_dsns(text: str):
    # Conservative extraction for DSN-like URLs
    pattern = re.compile(r"https?://[^\s'\"<>]+@[^/\s'\"<>]+/\d+")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        file_text = (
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

        dsns = extract_sentry_dsns(file_text)
        for dsn in dsns:
            if is_placeholder(dsn):
                findings.append(False)
            else:
                findings.append(validate_sentry_dsn(dsn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in findings:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()