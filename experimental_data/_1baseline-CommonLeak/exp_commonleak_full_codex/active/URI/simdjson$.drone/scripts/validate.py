import re
from urllib.parse import urlparse

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password", "pass"}
    return v in placeholders or v.startswith("your_")

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme in ("http", "https", "ftp") and p.username and p.password and p.hostname:
            if len(p.username) > 0 and len(p.password) > 0:
                if is_placeholder(p.username) or is_placeholder(p.password):
                    return "[INVALID]"
                return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """wget -O corpus.tar.gz http://testuser:TestPass123!@219.223.206.186:11451"""
        findings = []

        url_matches = re.findall(r'https?://[^\s\'"]+', text)
        for u in url_matches:
            if re.search(r'://[^/\s:@]+:[^/\s@]+@', u):
                findings.append(validate_basic_auth_url(u))

        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()