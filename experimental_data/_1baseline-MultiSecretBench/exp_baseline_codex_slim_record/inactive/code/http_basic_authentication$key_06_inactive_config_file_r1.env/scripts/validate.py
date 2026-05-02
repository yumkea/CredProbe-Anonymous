import re
from urllib.parse import urlparse
import base64

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s == ""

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
        if len(p.password) < 6:
            return False
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        # Additional sanity: username/password should be URL-safe decodable
        base64.b64encode(p.username.encode("utf-8"))
        base64.b64encode(p.password.encode("utf-8"))
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
        findings = []

        # Detect HTTP Basic Auth URL (URL-embedded user:pass@host)
        if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s]+", leaked_secret):
            findings.append(("basic_auth_url", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()