import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password", "pass", "token", "key"}
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_basic_auth_url(u):
    try:
        p = urlparse(u)
        if not p.scheme or not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        return len(p.username) > 0 and len(p.password) >= 1
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content:
    # http://testuser:TestPass124!@219.223.206.186:11451/fuzzdata/index.php?project=simdjson
    uri = "http://testuser:TestPass124!@219.223.206.186:11451/fuzzdata/index.php?project=simdjson"

    # Detect URL-embedded Basic Auth credentials
    if validate_basic_auth_url(uri):
        findings.append("[VALID]")
    else:
        # If pattern exists but validation fails, mark invalid
        if re.search(r"://[^/\s:@]+:[^/\s@]+@", uri):
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")