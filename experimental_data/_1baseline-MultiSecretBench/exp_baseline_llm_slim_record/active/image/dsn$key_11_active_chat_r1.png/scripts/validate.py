import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]+", v or ""):
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if is_placeholder(u.username):
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        host = u.hostname or ""
        if "sentry.io" not in host:
            return False
        path = (u.path or "").strip("/")
        if not path.isdigit():
            return False
        proj_id = int(path)
        if proj_id <= 0:
            return False
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    out = []
    dsn_re = re.compile(r"https?://[0-9a-fA-F]+@[^ \t\r\n]+/[\d]+")
    for m in dsn_re.finditer(text):
        out.append(("sentry_dsn", m.group(0)))
    return out

def main():
    try:
        file_text = """Mina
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
        candidates = extract_candidates(file_text)
        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in candidates:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()