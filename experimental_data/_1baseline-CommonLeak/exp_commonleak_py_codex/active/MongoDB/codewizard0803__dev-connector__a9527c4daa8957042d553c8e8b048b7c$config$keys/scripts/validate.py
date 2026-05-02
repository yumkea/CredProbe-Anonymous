import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "insert your mongodb connection uri here",
        "add your secret string or key here"
    }
    return s in placeholders or "your " in s or "insert " in s or "add your " in s

def validate_mongodb_uri(uri: str) -> bool:
    if not uri or is_placeholder(uri):
        return False
    if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
        return False
    try:
        p = urlparse(uri)
        return bool(p.scheme and p.netloc)
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    if not val or is_placeholder(val):
        return False
    return len(val.strip()) >= 8

if __name__ == "__main__":
    results = []

    # Extracted values from provided file content
    mongo_uri = ""
    secret_or_key = ""

    found = False

    # mongoURI key exists but value is empty placeholder
    if mongo_uri != "":
        found = True
        results.append("[VALID]" if validate_mongodb_uri(mongo_uri) else "[INVALID]")

    # secretOrKey key exists but value is empty placeholder
    if secret_or_key != "":
        found = True
        results.append("[VALID]" if validate_generic_secret(secret_or_key) else "[INVALID]")

    # Example MongoDB URI in commented block should still be analyzed as found secret in text
    example_mongo = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    if example_mongo:
        found = True
        results.append("[VALID]" if validate_mongodb_uri(example_mongo) else "[INVALID]")

    if not found:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)