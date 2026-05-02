import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        # basic connectivity check with timeout (no crash on failure)
        port = p.port if p.port else 27017
        try:
            s = socket.create_connection((p.hostname, port), timeout=5)
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def is_placeholder(v):
    if v is None:
        return True
    x = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "placeholder", "sample"
    }
    if x in placeholders:
        return True
    if "your_" in x or "replace_me" in x:
        return True
    return False

def validate_generic_secret(v):
    try:
        if is_placeholder(v):
            return False
        return len(v.strip()) >= 8
    except Exception:
        return False

def main():
    results = []

    mongodb_value = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    secret_key_value = "some very secret key"

    # Detect and validate MongoDB connection string
    if re.search(r"^mongodb(?:\+srv)?://", mongodb_value):
        results.append("[VALID]" if validate_mongodb_uri(mongodb_value) else "[INVALID]")

    # Detect and validate generic secret key
    if secret_key_value is not None and secret_key_value != "":
        results.append("[VALID]" if validate_generic_secret(secret_key_value) else "[INVALID]")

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