import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "your_api_key_here", "placeholder", "sample", "dummy", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_generic_secret(v):
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    mongodb_value = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    secret_key_value = "some very secret key"

    if validate_mongodb_uri(mongodb_value):
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    if validate_generic_secret(secret_key_value):
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")