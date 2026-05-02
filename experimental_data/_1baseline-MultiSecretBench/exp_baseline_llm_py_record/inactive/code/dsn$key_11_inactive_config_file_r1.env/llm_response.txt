import re
import sys
import json
import base64
from urllib.parse import urlparse

FILE_CONTENT = """APP_NAME=shadowforge
SECRET_TYPE="Sentry DSN"
SECRET_STATUS="inactive"
LEAKED_SECRET="https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in {"", "null", "none", "nil"}:
        return True
    bad = ["changeme", "change_me", "your_", "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder", "xxx", "xxxxx", "********"]
    return any(b in v for b in bad)

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip().strip('"').strip("'"))
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False
        if not u.hostname:
            return False
        if "sentry" not in u.hostname.lower():
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def extract_quoted_env_value(content: str, key: str):
    m = re.search(r"(?m)^\s*" + re.escape(key) + r"\s*=\s*(\"[^\"]*\"|'[^']*'|[^\r\n#]+)\s*$", content)
    if not m:
        return None
    v = m.group(1).strip()
    if (len(v) >= 2) and ((v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'")):
        v = v[1:-1]
    return v.strip()

def main():
    outputs = []

    try:
        leaked = extract_quoted_env_value(FILE_CONTENT, "LEAKED_SECRET")
        if leaked and validate_sentry_dsn(leaked):
            outputs.append("[VALID]")
        elif leaked:
            outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid evidence
        sys.stdout.write("[INVALID]\n")