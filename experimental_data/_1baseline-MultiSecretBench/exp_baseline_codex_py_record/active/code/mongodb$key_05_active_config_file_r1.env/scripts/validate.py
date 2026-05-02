import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if p.username.strip() == "" or p.password.strip() == "":
            return False
        if p.scheme == "mongodb" and (p.port is None):
            return False
        return True
    except:
        return False

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower().strip('"').strip("'")
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("mongodb", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if is_placeholder(value):
                print("[INVALID]")
                continue
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except:
        print("[INVALID]")

if __name__ == "__main__":
    main()