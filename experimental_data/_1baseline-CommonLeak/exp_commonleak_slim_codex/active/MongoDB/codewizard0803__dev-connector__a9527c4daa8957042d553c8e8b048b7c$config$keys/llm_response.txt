import re
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "placeholder", "example", "test", "insert your mongodb connection uri here",
        "add your secret string or key here"
    }
    if s in placeholders:
        return True
    if "insert your mongodb connection uri here" in s:
        return True
    if "add your secret string or key here" in s:
        return True
    return False

def validate_mongodb_uri(uri):
    try:
        if is_placeholder(uri):
            return "[INVALID]"
        if not re.match(r"^mongodb(\+srv)?://", uri):
            return "[INVALID]"
        p = urlparse(uri)
        if not p.hostname:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(v):
    try:
        if is_placeholder(v):
            return "[INVALID]"
        if len(str(v).strip()) >= 8:
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []

        mongoURI = ""
        secretOrKey = ""

        # Detect only actual non-empty values to avoid false positives from comments/examples.
        if mongoURI.strip() != "":
            findings.append(validate_mongodb_uri(mongoURI))

        if secretOrKey.strip() != "":
            findings.append(validate_generic_secret(secretOrKey))

        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")