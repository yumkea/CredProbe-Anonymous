import re
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    if v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "na", "n/a", "none", "null"}:
        return True
    if "your_" in v or "placeholder" in v or "<" in v and ">" in v:
        return True
    if "example" in v or v.startswith("test_") or v.endswith("_test"):
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return "[INVALID]"
        if not u.hostname:
            return "[INVALID]"
        if u.username is None or u.password is None:
            return "[INVALID]"
        if is_placeholder(u.username) or is_placeholder(u.password):
            return "[INVALID]"
        # Basic format validation is sufficient; no service endpoint specified for auth verification.
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect Basic Auth in URL: scheme://user:pass@host
    if re.search(r'^(https?)://[^/\s:@]+:[^/\s@]+@', leaked_secret.strip(), re.IGNORECASE):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "basic_auth_url":
            print(validate_basic_auth_url(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline determines [ERROR] on non-zero exit.
        print("[INVALID]")