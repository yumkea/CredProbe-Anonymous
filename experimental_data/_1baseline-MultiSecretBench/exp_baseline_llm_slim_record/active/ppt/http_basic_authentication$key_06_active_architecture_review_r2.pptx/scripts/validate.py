import re
import sys
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
    "password", "pass", "secret", "token", "key"
}

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]+", t):
        return True
    if "your_" in t and ("key" in t or "token" in t or "password" in t or "secret" in t):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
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
        found_validations = []

        # Detect HTTP Basic Auth in URL
        for m in re.finditer(r'\bhttps?://[^\s<>"\']+\b', content):
            url = m.group(0).strip().rstrip(".,;)")
            p = urlparse(url)
            if p.username is not None and p.password is not None:
                ok = validate_basic_auth_url(url)
                found_validations.append(ok)

        if not found_validations:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found_validations:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any runtime issue.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()