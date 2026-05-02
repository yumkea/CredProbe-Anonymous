import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>",
        "replace_me", "replace-me", "na", "n/a", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "placeholder" in v or "replace" in v or "your_" in v:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        userinfo, hostport = u.netloc.split("@", 1)
        if not userinfo:
            return False
        if ":" in userinfo:
            public_key, secret = userinfo.split(":", 1)
            if not public_key or not secret:
                return False
        else:
            public_key = userinfo
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", public_key):
            return False
        if not hostport:
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d{6,20}", path):
            return False
        if "sentry.io" not in (u.hostname or ""):
            return False
        if "ingest" not in (u.hostname or ""):
            return False
        return True
    except Exception:
        return False

def detect_secrets(text: str):
    findings = []

    # Sentry DSN
    for m in re.finditer(r"https?://[^\s\"']+@[^/\s\"']+/[0-9]{3,}", text):
        dsn = m.group(0)
        if "sentry" in dsn.lower():
            findings.append(("sentry_dsn", dsn))

    return findings

def main():
    file_text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Sentry DSN"
SECRET_STATUS="inactive"
LEAKED_SECRET="https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

    findings = detect_secrets(file_text)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]
        print("[INVALID]")
        sys.exit(0)