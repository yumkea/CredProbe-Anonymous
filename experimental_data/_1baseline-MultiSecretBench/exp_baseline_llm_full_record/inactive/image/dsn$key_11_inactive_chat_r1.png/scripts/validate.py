import re
import sys
import json
import base64
from urllib.parse import urlparse

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration:
https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|xxx+|changeme|change_me|your[_-]?key[_-]?here|your[_-]?token[_-]?here|todo|tbd|placeholder|example|sample|test|null|none|nil)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    if "<" in s2 and ">" in s2:
        return True
    return False

def validate_sentry_dsn(dsn: str) -> bool:
    if is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        key = u.username.strip()
        if not re.fullmatch(r"[a-fA-F0-9]{16,64}", key):
            return False
        host = u.hostname or ""
        if not host:
            return False
        if not re.fullmatch(r"o\d+\..+", host):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,20}", path):
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text: str):
    pat = re.compile(r"https?://[^\s\"'<>]+")
    out = []
    for m in pat.finditer(text):
        s = m.group(0)
        if "@o" in s and "sentry" in s:
            out.append(s)
    return out

def main():
    results = []
    try:
        dsns = find_sentry_dsns(FILE_TEXT)
        for dsn in dsns:
            ok = validate_sentry_dsn(dsn)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)