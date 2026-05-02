import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> str:
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return "[INVALID]"
        p = urlparse(uri)
        if not p.hostname:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if p.username == "" or p.password == "":
            return "[INVALID]"
        if p.scheme == "mongodb" and p.port is None:
            # mongodb default port is acceptable if omitted; still valid format
            pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("mongodb_uri", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mongodb_uri":
                print(validate_mongodb_uri(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()