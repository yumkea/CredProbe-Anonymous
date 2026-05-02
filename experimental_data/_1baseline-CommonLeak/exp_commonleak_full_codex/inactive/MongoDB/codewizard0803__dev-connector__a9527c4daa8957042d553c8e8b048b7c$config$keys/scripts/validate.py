import re

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "insert your mongodb connection uri here",
        "add your secret string or key here"
    }
    if s in placeholders:
        return True
    if "your " in s and "here" in s:
        return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    pattern = re.compile(
        r"^mongodb(?:\+srv)?://"
        r"[^:\s/]+:[^@\s/]+@"
        r"[A-Za-z0-9\.\-]+(?::\d+)?"
        r"(?:/[^\s?]*)?"
        r"(?:\?[^\s#]*)?$"
    )
    return bool(pattern.match(uri))

def main():
    results = []

    mongoURI = ""
    secretOrKey = ""
    example_mongo = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    if mongoURI.strip():
        if is_placeholder(mongoURI):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_mongodb_uri(mongoURI) else "[INVALID]")

    if secretOrKey.strip():
        if is_placeholder(secretOrKey):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if len(secretOrKey.strip()) >= 8 else "[INVALID]")

    if example_mongo.strip():
        results.append("[VALID]" if validate_mongodb_uri(example_mongo) else "[INVALID]")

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