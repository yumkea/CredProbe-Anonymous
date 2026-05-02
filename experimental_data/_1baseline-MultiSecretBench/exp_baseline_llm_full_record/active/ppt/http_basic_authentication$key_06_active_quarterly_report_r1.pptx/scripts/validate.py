import re
import sys
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    if re.fullmatch(r"[x\*]+", v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname:
        return False
    if p.username is None or p.password is None:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    if len(p.username) < 1 or len(p.password) < 8:
        return False
    if p.port is not None and not (1 <= int(p.port) <= 65535):
        return False
    try:
        token = base64.b64encode((p.username + ":" + p.password).encode("utf-8")).decode("ascii")
        base64.b64decode(token.encode("ascii"), validate=True)
    except Exception:
        return False
    return True

def main():
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass123!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        for m in re.finditer(r'\bhttps?://[^\s<>"\']+', content):
            u = m.group(0).strip().rstrip(").,;]")
            if re.search(r"https?://[^/\s:@]+:[^/\s@]+@[^/\s]+", u):
                found.append(("basic_auth_url", u))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(value)
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()