import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb" and p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = "DATABASE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db\n"
        m = re.search(r'^\s*DATABASE\s*=\s*(mongodb(?:\+srv)?://\S+)\s*$', content, re.MULTILINE)
        if m:
            uri = m.group(1)
            results.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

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