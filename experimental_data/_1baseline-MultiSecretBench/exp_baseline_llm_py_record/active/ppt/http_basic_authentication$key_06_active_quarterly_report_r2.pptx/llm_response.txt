import re
import base64
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
}

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    if v.startswith("example"):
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
        if not p.username.strip() or not p.password.strip():
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False

        # Basic sanity checks (no live auth endpoint specified; validate structure)
        # Ensure username/password do not contain spaces/control chars.
        if re.search(r"[\s\x00-\x1f\x7f]", p.username) or re.search(r"[\s\x00-\x1f\x7f]", p.password):
            return False

        # Ensure can be encoded to Basic header safely
        cred = (p.username + ":" + p.password).encode("utf-8")
        _ = base64.b64encode(cred).decode("ascii")

        # Port if present should be valid int
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    # Embedded extracted value from file content
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect: URL-embedded basic auth
    if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s]+", basic_auth_url.strip()):
        findings.append(("basic_auth_url", basic_auth_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        try:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; do not print [ERROR]
        print("[INVALID]")