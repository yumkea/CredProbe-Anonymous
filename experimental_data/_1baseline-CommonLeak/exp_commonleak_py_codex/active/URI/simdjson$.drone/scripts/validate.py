import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "sample", "dummy"}
    return s in placeholders or s.startswith("your_")

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if p.username is None or p.password is None:
            return False
        if not p.hostname:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        return len(p.username) > 0 and len(p.password) >= 1
    except Exception:
        return False

def main():
    results = []
    content = """wget -O corpus.tar.gz http://testuser:TestPass123!@219.223.206.186:11451"""

    url_matches = re.findall(r'https?://[^\s\'"]+', content)
    for u in url_matches:
        if "@" in u and "://" in u:
            results.append("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")