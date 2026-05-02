import re
import sys
import json
import base64
from urllib.parse import urlparse

CONTENT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key", "yourtoken",
    "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
    "sample", "dummy", "redacted", "replace_me", "replace-me", "password", "passwd"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    if "your_" in v or "your-" in v:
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
        if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        if not re.search(r"^o\d+\.", host):
            return False
        proj = (u.path or "").lstrip("/").strip()
        if not re.fullmatch(r"\d{6,}", proj):
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text: str):
    # Conservative DSN regex
    pattern = re.compile(r"https?://[0-9a-fA-F]{32}@o\d+\.ingest\.[A-Za-z0-9\.-]*sentry\.io/\d+")
    return pattern.findall(text)

def main():
    outputs = []
    try:
        dsns = find_sentry_dsns(CONTENT)
        for dsn in dsns:
            if is_placeholder(dsn):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_sentry_dsn(dsn) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; treat as invalid finding when something goes wrong.
        # If nothing was found before error, still must not output [ERROR].
        try:
            if outputs:
                for _ in outputs:
                    print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[NOT_FOUND]")
        sys.exit(0)