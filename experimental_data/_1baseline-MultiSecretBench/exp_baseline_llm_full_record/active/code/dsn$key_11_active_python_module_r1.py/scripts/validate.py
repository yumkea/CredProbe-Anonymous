import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "tbd", "xxx", "example", "<placeholder>", "placeholder", "test"
    ]
    return v in placeholders or v.startswith("example_") or v.endswith("_example")

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
            return False
        host = (u.hostname or "").strip()
        if not host:
            return False
        if "ingest" not in host or "sentry.io" not in host:
            return False
        path = (u.path or "").strip()
        m = re.fullmatch(r"/(\d+)", path)
        if not m:
            return False
        project_id = m.group(1)
        if not (1 <= len(project_id) <= 20):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    # Embedded extracted value from provided file content
    sentry_dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456"
    found.append(("sentry_dsn", sentry_dsn))

    outputs = []
    for kind, val in found:
        try:
            if kind == "sentry_dsn":
                outputs.append("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                line = "[INVALID]"
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not output [ERROR]
        print("[INVALID]")
        sys.exit(0)