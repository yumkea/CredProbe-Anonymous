import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {"xxx", "changeme", "todo", "example", "test", "your_key_here", "<placeholder>"}
    return s in placeholders or "your_" in s and "_here" in s

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme in ("http", "https", "ftp") and p.username and p.password:
            if is_placeholder(p.username) or is_placeholder(p.password):
                return "[INVALID]"
            if len(p.password) >= 8:
                return "[VALID]"
            return "[INVALID]"
    except Exception:
        return "[INVALID]"
    return None

def validate_password_like(value):
    if not value or is_placeholder(value):
        return "[INVALID]"
    return "[VALID]" if len(value) >= 8 else "[INVALID]"

def main():
    findings = []

    url = "http://testuser:TestPass123!@219.223.206.186:11451"
    r = validate_basic_auth_url(url)
    if r:
        findings.append(r)
        parsed = urlparse(url)
        findings.append(validate_password_like(parsed.password))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")