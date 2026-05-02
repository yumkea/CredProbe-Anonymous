import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if not p.username or not p.password:
            return False
        return True
    except Exception:
        return False

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>",
        "example", "test", "password", "secret", "apikey", "api_key"
    }
    return v in placeholders

if __name__ == "__main__":
    results = []
    try:
        content = "MONGO_URL = mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\nPORT = 5010\n"

        mongo_match = re.search(r'MONGO_URL\s*=\s*([^\n]+)', content)
        if mongo_match:
            mongo_url = mongo_match.group(1).strip()
            if validate_mongodb_uri(mongo_url) and not is_placeholder(mongo_url):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")