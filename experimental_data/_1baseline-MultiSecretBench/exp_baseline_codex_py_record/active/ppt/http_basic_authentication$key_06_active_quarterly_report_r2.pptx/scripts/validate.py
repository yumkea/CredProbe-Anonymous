import re
import base64
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "secret", "token", "apikey", "api_key", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        # Build Authorization header token format check
        token = f"{p.username}:{p.password}".encode("utf-8")
        b64 = base64.b64encode(token).decode("ascii")
        base64.b64decode(b64.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        # Extracted from provided file content
        basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
        if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s]+$", basic_auth_url):
            findings.append(("basic_auth_url", basic_auth_url))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")